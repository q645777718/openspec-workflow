#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""人工审批门禁：自动流程跑完后，由人类对 run / labels / final 做 approve/reject。

Agent 只能：
- 生成审批请求（request）
- 记录人类给出的决定（decide）——必须由人类提供 reviewer 身份与理由

Agent 不能：
- 代替人类 approve/reject
- 把 draft 标签改成 approved（labels 门禁还要求已完成的 review.json）
- 在 overall != EVALUATED 时批准 final

用法：
    python3 eval/intent/runner/intent_gate.py request \
      --dataset-dir ... --split holdout --runs-dir <runs> \
      [--score-report <report.json>] --out <gate-dir>

    python3 eval/intent/runner/intent_gate.py decide \
      --request <gate-dir>/gate-request.json --gate run|labels|scoring|final \
      --decision approve|reject --reviewer '<human-id>' --reason '<why>' \
      --out <gate-dir> [--review-file <review.json>]

退出码：0 已记录/已生成；2 被门禁阻止；1 参数/读取错误。
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import secrets
import subprocess
import sys

RUNNER_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, RUNNER_DIR)
import identity_verifier as IV  # noqa: E402
import intent_dataset as DS  # noqa: E402
import intent_review as RV  # noqa: E402
import intent_status as ST  # noqa: E402

GATES = ("run", "labels", "scoring", "final")

HOST_ADAPTERS = {
    "zcode": {"popup": "supported", "adapter": "zcode-question-tool",
              "mode": "host-popup",
              "instruction": "由 Agent 调用宿主的结构化提问工具（AskUserQuestion）弹出 gate 选项"},
    "cursor": {"popup": "unknown", "adapter": None, "mode": "fallback",
               "instruction": "未验证 Cursor 是否有等价提问工具；回退到 gate-request + chat/CLI"},
    "claude-code": {"popup": "unknown", "adapter": None, "mode": "fallback",
                    "instruction": "未验证 Claude Code 是否有等价提问工具；回退到 gate-request + chat/CLI"},
    "codex": {"popup": "unknown", "adapter": None, "mode": "fallback",
              "instruction": "未验证 Codex 是否有等价提问工具；回退到 gate-request + chat/CLI"},
    "ci": {"popup": "unsupported", "adapter": None, "mode": "blocked",
           "instruction": "CI 无人类审批通道；保持 BLOCKED，等待外部审批"},
    "unknown": {"popup": "unknown", "adapter": None, "mode": "fallback",
                "instruction": "未知宿主；回退到 gate-request + chat/CLI，不自动批准"},
}


def _parent_chain(max_depth: int = 5) -> list[str]:
    out = []
    pid = os.getppid()
    for _ in range(max_depth):
        try:
            comm = subprocess.run(["ps", "-o", "comm=", "-p", str(pid)],
                                  capture_output=True, text=True, timeout=2).stdout.strip()
            if not comm:
                break
            out.append(comm)
            ppid = subprocess.run(["ps", "-o", "ppid=", "-p", str(pid)],
                                  capture_output=True, text=True, timeout=2).stdout.strip()
            if not ppid or ppid == "0":
                break
            pid = int(ppid)
        except (OSError, ValueError, subprocess.SubprocessError):
            break
    return out


def _git_user() -> str | None:
    try:
        out = subprocess.run(["git", "config", "user.name"], capture_output=True,
                             text=True, timeout=2).stdout.strip()
        return out or None
    except (OSError, subprocess.SubprocessError):
        return None


def detect_host(environ: dict | None = None, parents: list[str] | None = None,
                home: str | None = None, git_name: str | None = None) -> dict:
    """探测当前 Agent 宿主与审批通道；不能证明的宿主一律回退，不假设弹窗。"""
    env = os.environ if environ is None else environ
    parents = _parent_chain() if parents is None else parents
    home = os.path.expanduser("~") if home is None else home
    names = list(env.keys())
    chain = " ".join(parents).lower()

    def has_prefix(*prefixes):
        return any(name.startswith(p) for name in names for p in prefixes)

    host, confidence, evidence = "unknown", "low", []
    if str(env.get("CI", "")).strip().lower() in ("1", "true", "yes"):
        host, confidence = "ci", "high"
        evidence.append("CI env")
    elif has_prefix("ZCODE_") or "zcode" in chain:
        host, confidence = "zcode", "high"
        evidence.append("ZCode env/process markers")
    elif has_prefix("CURSOR_") or "cursor" in chain:
        host, confidence = "cursor", "high"
        evidence.append("Cursor env/process markers")
    elif has_prefix("CLAUDE", "CLAUDECODE") or "claude" in chain:
        host, confidence = "claude-code", "high"
        evidence.append("Claude Code env/process markers")
    elif has_prefix("CODEX") or "codex" in chain:
        host, confidence = "codex", "high"
        evidence.append("Codex env/process markers")
    else:
        markers = [d for d in (".zcode", ".cursor", ".claude", ".codex")
                   if os.path.isdir(os.path.join(home, d))]
        if markers:
            evidence.append("home markers only: " + ",".join(markers))
    if host == "zcode":
        evidence.append("current ZCode session exposes a structured question tool")
    adapter = dict(HOST_ADAPTERS.get(host, HOST_ADAPTERS["unknown"]))
    return {
        "host": host,
        "confidence": confidence,
        "evidence": evidence,
        "parent_chain": parents[:5],
        "popup": adapter["popup"],
        "adapter": adapter["adapter"],
        "approval_mode": adapter["mode"],
        "instruction": adapter["instruction"],
        "fallback": "gate-request.json + chat/CLI decide; 无人类通道则保持 BLOCKED",
        "identity": {
            "suggested_reviewer": git_name if git_name is not None else _git_user(),
            "identity_verified": False,
            "note": "弹窗/CLI 都不是密码学身份认证；reviewer 仍为自述",
        },
    }


def _now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _sha_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _run_by(runs_dir: str) -> str:
    path = os.path.join(runs_dir, "manifest.json")
    if not os.path.isfile(path):
        return ""
    try:
        meta = DS.read_json_strict(path).get("_meta") or {}
        return str(meta.get("run_by") or "")
    except (OSError, ValueError):
        return ""


PROFILE_REL = os.path.join(".flow", "approval-profile.json")


def _profile_path(target: str) -> str:
    return os.path.join(os.path.abspath(target), PROFILE_REL)


def _read_profile(target: str) -> dict | None:
    path = _profile_path(target)
    if not os.path.isfile(path):
        return None
    try:
        return DS.read_json_strict(path)
    except (OSError, ValueError):
        return None


def _write_profile(target: str, profile: dict):
    path = _profile_path(target)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(profile, ensure_ascii=False, indent=2) + "\n")


def bootstrap(target: str, action: str = "request", force: bool = False,
              reviewer: str = "", decision: str = "", smoke_ok: bool = False,
              runner: str = "", identity_token: str = "",
              identity_verifier: str = "none", identity_cmd: str = "",
              require_identity: bool = False) -> dict:
    """首次 /sdd 的审批通道引导。request 只写 pending；confirm 才写 READY。"""
    target = os.path.abspath(target)
    current = _read_profile(target)
    host = detect_host()
    if action == "status":
        return {"status": (current or {}).get("status") if current else "MISSING",
                "profile": current, "host": host}
    runner = runner or os.environ.get("INTENT_RUN_BY") or "agent"
    if action == "request":
        if current and not force:
            if current.get("status") == "BLOCKED":
                return {"status": "BLOCKED", "profile": current, "host": host,
                        "problems": ["已有 profile 为 BLOCKED；需人工处理或 --force 重建"]}
            if (current.get("host") or {}).get("host") == host["host"]:
                return {"status": "EXISTS", "profile": current, "host": host}
            return {"status": "BLOCKED",
                    "problems": [f"宿主从 {current.get('host', {}).get('host')} "
                                 f"变为 {host['host']}；需 --force 重新 bootstrap"]}
        profile = {
            "version": 1,
            "kind": "approval-profile",
            "target": target,
            "host": host,
            "approval_mode": host["approval_mode"],
            "popup": host["popup"],
            "popup_verified": False,
            "reviewer": None,
            "reviewer_source": None,
            "identity_verified": False,
            "identity_policy": {
                "verifier": identity_verifier or
                (os.environ.get("INTENT_GATE_IDENTITY_VERIFIER") or "none"),
                "require_verified": bool(require_identity),
            },
            "runner": runner,
            "status": ("BLOCKED" if host["approval_mode"] == "blocked" else "PENDING"),
            "bootstrapped_at": _now(),
            "notes": [host["instruction"], host["fallback"]],
        }
        profile["profile_sha256"] = _sha_text(json.dumps(
            {k: v for k, v in profile.items() if k != "profile_sha256"},
            ensure_ascii=False, sort_keys=True))
        _write_profile(target, profile)
        return {"status": profile["status"], "profile": profile, "host": host,
                "next": ("必须由 Agent 调用宿主结构化提问工具确认审批通道与 reviewer，"
                         "再执行 bootstrap --action confirm --smoke-ok"
                         if host["approval_mode"] == "host-popup"
                         else "按 profile 的 fallback/blocked 指引处理；不要自动批准")}
    if action != "confirm":
        return {"status": "BLOCKED", "problems": [f"未知 bootstrap action {action!r}"]}
    if not current:
        return {"status": "BLOCKED", "problems": ["缺 approval-profile；先 bootstrap --action request"]}
    if current.get("status") not in ("PENDING",):
        return {"status": "BLOCKED",
                "problems": [f"profile 状态={current.get('status')}，不是 PENDING"]}
    problems = []
    if current.get("profile_sha256") != _profile_sha(current):
        problems.append("profile_sha256 与内容不一致（被篡改）")
    if (current.get("host") or {}).get("host") != host["host"]:
        problems.append(f"宿主从 {current.get('host', {}).get('host')} 变为 {host['host']}；"
                        "需 bootstrap --force 重新开始")
    profile_runner = str(current.get("runner") or "")
    if runner and profile_runner and runner != profile_runner:
        problems.append("confirm 的 runner 与 profile 记录不一致")
    runner = profile_runner or runner
    reviewer = (reviewer or "").strip()
    if not reviewer or reviewer.startswith("<"):
        problems.append("reviewer 缺失或仍是占位")
    if reviewer and reviewer == runner:
        problems.append("reviewer == runner：同一人不能确认自己的审批通道")
    if decision not in ("approve", "reject"):
        problems.append("decision 须为 approve/reject")
    if current.get("approval_mode") == "host-popup" and decision == "approve" and not smoke_ok:
        problems.append("host-popup 模式必须 --smoke-ok（弹窗验证已实际完成）")
    ident = {"verified": False, "problems": [], "identity": {}}
    if identity_verifier not in ("none", "") or identity_token:
        ident = IV.verify(identity_verifier, identity_token,
                          current.get("profile_sha256") or _profile_sha(current),
                          "bootstrap", decision, runner,
                          os.path.join(os.path.abspath(target), ".flow"), identity_cmd)
        if not ident.get("verified"):
            problems.append("identity 验证失败：" +
                            "；".join(ident.get("problems") or ["unknown"]))
    policy = current.get("identity_policy") or {}
    require_identity = bool(require_identity or policy.get("require_verified"))
    if identity_verifier in ("none", "") and policy.get("verifier") not in (None, "none", ""):
        identity_verifier = policy["verifier"]
    if require_identity and not ident.get("verified"):
        problems.append("要求强身份，但 identity.verified=false")
    if ident.get("verified"):
        token_reviewer = (ident.get("identity") or {}).get("reviewer")
        if token_reviewer not in (None, reviewer):
            problems.append("命令行 reviewer 与 identity token 的 reviewer 不一致")
    if problems:
        return {"status": "BLOCKED", "problems": problems}
    current.update({
        "status": "READY" if decision == "approve" else "REJECTED",
        "reviewer": reviewer,
        "reviewer_source": "host-popup-confirmed" if current.get("approval_mode") == "host-popup"
        else "fallback-confirmed",
        "popup_verified": bool(smoke_ok and current.get("approval_mode") == "host-popup"),
        "identity_verified": bool(ident.get("verified")),
        "identity": ident.get("identity") or {},
        "identity_policy": {
            "verifier": identity_verifier or (os.environ.get("INTENT_GATE_IDENTITY_VERIFIER") or "none"),
            "require_verified": bool(require_identity),
        },
        "confirmed_at": _now(),
    })
    current["profile_sha256"] = _profile_sha(current)
    _write_profile(target, current)
    return {"status": current["status"], "profile": current}


def _profile_sha(profile: dict) -> str:
    return _sha_text(json.dumps(
        {k: v for k, v in profile.items() if k != "profile_sha256"},
        ensure_ascii=False, sort_keys=True))


def _resolve_target(target: str, near: str = "") -> str:
    """显式 target 优先；否则从输出目录向上找 approval-profile；找不到就停在 near（会 BLOCKED）。"""
    if target:
        return os.path.abspath(target)
    cur = os.path.abspath(near or ".")
    for _ in range(6):
        if os.path.isfile(os.path.join(cur, PROFILE_REL)):
            return cur
        parent = os.path.dirname(cur)
        if parent == cur:
            break
        cur = parent
    return os.path.abspath(near or ".")


def _profile_ready(target: str) -> tuple[dict | None, list[str]]:
    profile = _read_profile(target)
    problems = []
    if not profile:
        return None, ["缺 .flow/approval-profile.json ⇒ 先 bootstrap"]
    if profile.get("status") != "READY":
        problems.append(f"approval-profile 状态={profile.get('status')}，不是 READY")
    if profile.get("profile_sha256") != _profile_sha(profile):
        problems.append("approval-profile 的 profile_sha256 与内容不一致（被篡改）")
    return profile, problems


def make_request(dataset_dir: str, split: str, runs_dir: str,
                 score_report_path: str, out_dir: str, target: str = "") -> dict:
    target = _resolve_target(target, out_dir)
    profile, profile_problems = _profile_ready(target)
    if profile_problems:
        return {"status": "BLOCKED", "problems": profile_problems,
                "target": os.path.abspath(target)}
    if (profile.get("host") or {}).get("host") != detect_host()["host"]:
        return {"status": "BLOCKED",
                "problems": ["approval-profile 的宿主与当前宿主不一致；重新 bootstrap --force"],
                "target": os.path.abspath(target)}
    report = None
    if score_report_path:
        report = DS.read_json_strict(score_report_path)
    statuses = ST.compute_statuses(dataset_dir, split, runs_dir, score_report=report)
    request_id = "gate-" + secrets.token_hex(6)
    runner = _run_by(runs_dir)
    host = detect_host()
    gates = {
        "run": {
            "state": statuses["run"]["status"],
            "approve_precondition": "run.status == RUN_COMPLETE",
            "can_approve": statuses["run"]["status"] == "RUN_COMPLETE",
            "reason": statuses["run"]["reason"],
        },
        "labels": {
            "state": statuses["labels"]["status"],
            "approve_precondition": "提供逐条 review.json 且 import-labels dry-run 通过",
            "can_approve": False,
            "reason": ("需要真实独立审核人的 review.json；不能仅凭本门禁批准"
                       if statuses["labels"]["status"] != "LABELS_APPROVED"
                       else "标签已批准"),
        },
        "scoring": {
            "state": statuses["scoring"]["status"],
            "approve_precondition": "独立盲评导入完成（SCORING_COMPLETE）",
            "can_approve": statuses["scoring"]["status"] == "SCORING_COMPLETE",
            "reason": statuses["scoring"]["reason"],
        },
        "final": {
            "state": statuses["overall"]["status"],
            "approve_precondition": "overall == EVALUATED",
            "can_approve": statuses["overall"]["status"] == "EVALUATED",
            "reason": "；".join(statuses["overall"]["missing"]) or "全部前置条件成立",
        },
    }
    request = {
        "kind": "human-approval-request",
        "request_id": request_id,
        "created_at": _now(),
        "dataset": statuses["dataset"],
        "dataset_dir": os.path.abspath(dataset_dir),
        "project_root": os.path.abspath(target),
        "split": split,
        "runner": runner,
        "host": host,
        "approval": {"mode": host["approval_mode"], "popup": host["popup"],
                     "adapter": host["adapter"], "instruction": host["instruction"]},
        "identity_policy": profile.get("identity_policy") or {
            "verifier": os.environ.get("INTENT_GATE_IDENTITY_VERIFIER") or "none",
            "require_verified": str(os.environ.get("INTENT_GATE_REQUIRE_IDENTITY", ""))
            .strip().lower() in ("1", "true", "yes"),
            "note": "verify=none 时 identity_verified 永远为 false；可用 hmac/command/oidc/github",
        },
        "statuses": statuses,
        "gates": gates,
        "rules": [
            "reviewer 必须是非空真实身份，且不得等于 runner",
            "labels 仅凭 approve 不会写盘；必须附 review.json 并通过 import-labels 校验",
            "final 只有在 overall=EVALUATED 时才允许 approve",
            "reject 必须给理由；决定只追加记录，不改写运行/评分证据",
        ],
    }
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "gate-request.json"), "w", encoding="utf-8") as fh:
        fh.write(json.dumps(request, ensure_ascii=False, indent=2) + "\n")
    lines = [
        "# 人工审批请求",
        "",
        f"- request_id: `{request_id}`",
        f"- runner: `{runner}`",
        f"- host: `{host['host']}`（popup={host['popup']}，mode={host['approval_mode']}）",
        f"- overall: **{statuses['overall']['status']}**",
        "",
        "| Gate | 当前状态 | 可 approve？ | 前置条件 / 原因 |",
        "|------|----------|--------------|------------------|",
    ]
    for gate in GATES:
        g = gates[gate]
        lines.append(f"| {gate} | {g['state']} | {'YES' if g['can_approve'] else 'NO'} | "
                     f"{g['approve_precondition']}；{g['reason']} |")
    lines += ["", "## 如何决定（由人类执行）", "",
              "```bash",
              "python3 eval/intent/runner/intent_gate.py decide \\",
              f"  --request {out_dir}/gate-request.json --gate <run|labels|scoring|final> \\",
              "  --decision <approve|reject> --reviewer '<human-id>' \\",
              "  --reason '<理由>' --out " + out_dir,
              "```", "",
              "Agent 不会代填 reviewer，也不会代替你 approve/reject。", ""]
    with open(os.path.join(out_dir, "gate-request.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    return request


def decide(request_path: str, gate: str, decision: str, reviewer: str,
           reason: str, out_dir: str, review_file: str = "",
           identity_token: str = "", identity_verifier: str = "none",
           identity_cmd: str = "", require_identity: bool = False) -> dict:
    request = DS.read_json_strict(request_path)
    problems = []
    target = request.get("project_root") or ""
    if not target:
        problems = ["gate request 缺 project_root（旧请求）⇒ 重新 bootstrap/request"]
        profile, profile_problems = None, []
    else:
        profile, profile_problems = _profile_ready(target)
    problems.extend(profile_problems)
    if profile:
        policy = profile.get("identity_policy") or {}
        require_identity = bool(require_identity or policy.get("require_verified"))
        if identity_verifier in ("none", "") and policy.get("verifier") not in (None, "none", ""):
            identity_verifier = policy["verifier"]
        if (profile.get("host") or {}).get("host") != detect_host()["host"]:
            problems.append("approval-profile 的宿主与当前宿主不一致（需重新 bootstrap --force）")
        if request.get("host", {}).get("host") not in (None, profile.get("host", {}).get("host")):
            problems.append("gate request 的宿主与 approval-profile 不一致")
    if gate not in GATES:
        problems.append(f"未知 gate {gate!r}")
    if decision not in ("approve", "reject"):
        problems.append(f"decision 越域 {decision!r}")
    reviewer = (reviewer or "").strip()
    if not reviewer or reviewer.startswith("<"):
        problems.append("reviewer 缺失或仍是占位符")
    runner = str(request.get("runner") or "").strip()
    profile_runner = str((profile or {}).get("runner") or "").strip()
    if reviewer and runner and reviewer == runner:
        problems.append("reviewer == runner：同一人不能审批自己的运行")
    if reviewer and profile_runner and reviewer == profile_runner:
        problems.append("reviewer == profile.runner：同一人不能审批自己的运行")
    if decision == "reject" and not (reason or "").strip():
        problems.append("reject 必须给理由")
    g = (request.get("gates") or {}).get(gate) or {}
    if decision == "approve":
        if gate == "labels":
            if not review_file or not os.path.isfile(review_file):
                problems.append("labels approve 必须附 --review-file（逐条审核结果）")
            else:
                try:
                    dataset_dir = request.get("dataset_dir") or _dataset_dir_from_request(
                        request_path)
                    dry = RV.import_labels(dataset_dir, request["split"],
                                           review_file, runner, apply=False)
                    if dry.get("status") != "VALID":
                        problems.append("review.json 校验未通过：" +
                                        "；".join(dry.get("problems") or []))
                except (OSError, ValueError) as exc:
                    problems.append(f"review.json 不可校验：{exc}")
        else:
            st = (request.get("statuses") or {})
            need = {"run": ("run", "RUN_COMPLETE"),
                    "scoring": ("scoring", "SCORING_COMPLETE"),
                    "final": ("overall", "EVALUATED")}.get(gate)
            if not need:
                problems.append(f"未知 gate {gate!r}")
            else:
                key, want = need
                got = (st.get(key) or {}).get("status")
                if got != want:
                    problems.append(f"{gate} 当前状态={got}，须为 {want} 才可 approve")
    request_sha = _sha_text(json.dumps(request, ensure_ascii=False, sort_keys=True))
    ident = IV.verify(identity_verifier, identity_token, request_sha, gate, decision,
                      runner, os.path.join(os.path.abspath(target), ".flow"), identity_cmd)
    if require_identity and not ident.get("verified"):
        problems.append("要求强身份认证，但 identity.verified=false："
                        + "；".join(ident.get("problems") or []))
    elif identity_verifier not in ("none", ""):
        if not ident.get("verified"):
            problems.append("identity 验证失败：" +
                            "；".join(ident.get("problems") or ["unknown"]))
        elif ident.get("identity", {}).get("reviewer") not in (None, reviewer):
            problems.append("命令行 reviewer 与 identity token 的 reviewer 不一致")
    if problems:
        return {"status": "BLOCKED", "problems": problems}

    record = {
        "request_id": request.get("request_id"),
        "request_sha256": request_sha,
        "gate": gate,
        "decision": decision,
        "reviewer": reviewer,
        "decided_at": _now(),
        "reason": reason,
        "gate_state": g.get("state"),
        "host": (request.get("host") or {}).get("host"),
        "approval_mode": (request.get("approval") or {}).get("mode"),
        "identity_verified": bool(ident.get("verified")),
        "identity": ident.get("identity") or {},
        "review_file": os.path.abspath(review_file) if review_file else None,
    }
    os.makedirs(out_dir, exist_ok=True)
    ledger_path = os.path.join(out_dir, "decisions.json")
    ledger = {"request_id": request.get("request_id"), "decisions": []}
    if os.path.isfile(ledger_path):
        try:
            ledger = DS.read_json_strict(ledger_path)
        except (OSError, ValueError):
            ledger = {"request_id": request.get("request_id"), "decisions": []}
    ledger.setdefault("decisions", []).append(record)
    with open(ledger_path, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(ledger, ensure_ascii=False, indent=2) + "\n")
    return {"status": "RECORDED", "decision": record}


def _dataset_dir_from_request(request_path: str) -> str:
    # gate-request 不保存绝对 dataset 路径；从 gate 目录回推仓库根
    here = os.path.abspath(request_path)
    for _ in range(8):
        here = os.path.dirname(here)
        cand = os.path.join(here, "eval", "intent", "datasets", "intent-v3")
        if os.path.isdir(cand):
            return cand
    return "eval/intent/datasets/intent-v3"


def show_status(request_path: str, out_dir: str) -> dict:
    request = DS.read_json_strict(request_path)
    ledger_path = os.path.join(out_dir, "decisions.json")
    decisions = []
    if os.path.isfile(ledger_path):
        try:
            decisions = DS.read_json_strict(ledger_path).get("decisions") or []
        except (OSError, ValueError):
            decisions = []
    return {"request_id": request.get("request_id"),
            "gates": request.get("gates"), "decisions": decisions}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="intent 人工审批门禁")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("request")
    p.add_argument("--dataset-dir", required=True)
    p.add_argument("--split", choices=("dev", "holdout"), required=True)
    p.add_argument("--runs-dir", required=True)
    p.add_argument("--score-report", default="")
    p.add_argument("--target", default="")
    p.add_argument("--out", required=True)
    p = sub.add_parser("decide")
    p.add_argument("--request", required=True)
    p.add_argument("--gate", choices=GATES, required=True)
    p.add_argument("--decision", choices=("approve", "reject"), required=True)
    p.add_argument("--reviewer", required=True)
    p.add_argument("--reason", default="")
    p.add_argument("--out", required=True)
    p.add_argument("--review-file", default="")
    p.add_argument("--identity-token", default="")
    p.add_argument("--identity-verifier",
                   choices=("none", "hmac", "command", "oidc", "github"),
                   default=os.environ.get("INTENT_GATE_IDENTITY_VERIFIER") or "none")
    p.add_argument("--identity-cmd", default="")
    p.add_argument("--require-verified-identity", action="store_true",
                   default=str(os.environ.get("INTENT_GATE_REQUIRE_IDENTITY", ""))
                   .strip().lower() in ("1", "true", "yes"))
    p = sub.add_parser("status")
    p.add_argument("--request", required=True)
    p.add_argument("--out", required=True)
    p = sub.add_parser("bootstrap")
    p.add_argument("--target", default=".")
    p.add_argument("--action", choices=("request", "confirm", "status"), default="request")
    p.add_argument("--force", action="store_true")
    p.add_argument("--reviewer", default="")
    p.add_argument("--decision", choices=("approve", "reject"), default="")
    p.add_argument("--smoke-ok", action="store_true")
    p.add_argument("--runner", default="")
    p.add_argument("--identity-token", default="")
    p.add_argument("--identity-verifier",
                   choices=("none", "hmac", "command", "oidc", "github"),
                   default=os.environ.get("INTENT_GATE_IDENTITY_VERIFIER") or "none")
    p.add_argument("--identity-cmd", default="")
    p.add_argument("--require-verified-identity", action="store_true")
    p = sub.add_parser("host")
    p = sub.add_parser("decide-interactive")
    p.add_argument("--request", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--review-file", default="")
    p.add_argument("--identity-token", default="")
    p.add_argument("--identity-verifier",
                   choices=("none", "hmac", "command", "oidc", "github"),
                   default=os.environ.get("INTENT_GATE_IDENTITY_VERIFIER") or "none")
    p.add_argument("--identity-cmd", default="")
    p.add_argument("--require-verified-identity", action="store_true")
    args = ap.parse_args(argv)
    try:
        if args.cmd == "bootstrap":
            out = bootstrap(args.target, args.action, args.force, args.reviewer,
                            args.decision, args.smoke_ok, args.runner,
                            args.identity_token, args.identity_verifier,
                            args.identity_cmd, args.require_verified_identity)
            print(json.dumps(out, ensure_ascii=False, indent=2))
            if out.get("status") == "BLOCKED":
                return 2
            return 0 if out["status"] in ("PENDING", "READY", "EXISTS", "REJECTED") else 2
        if args.cmd == "host":
            print(json.dumps(detect_host(), ensure_ascii=False, indent=2))
            return 0
        if args.cmd == "decide-interactive":
            if not sys.stdin.isatty():
                print("BLOCKED: 非交互终端；请回退到 gate-request + decide 或宿主弹窗",
                      file=sys.stderr)
                return 2
            gate = input("gate (run/labels/scoring/final): ").strip()
            decision = input("decision (approve/reject): ").strip()
            reviewer = input("reviewer identity: ").strip()
            reason = input("reason: ").strip()
            out = decide(args.request, gate, decision, reviewer, reason,
                         args.out, args.review_file, args.identity_token,
                         args.identity_verifier, args.identity_cmd,
                         args.require_verified_identity)
            print(json.dumps(out, ensure_ascii=False, indent=2))
            return 0 if out["status"] == "RECORDED" else 2
        if args.cmd == "request":
            req = make_request(args.dataset_dir, args.split, args.runs_dir,
                               args.score_report, args.out, args.target)
            print(json.dumps(req, ensure_ascii=False, indent=2))
            return 0 if req.get("status") != "BLOCKED" else 2
        if args.cmd == "decide":
            out = decide(args.request, args.gate, args.decision, args.reviewer,
                         args.reason, args.out, args.review_file,
                         args.identity_token, args.identity_verifier,
                         args.identity_cmd, args.require_verified_identity)
            print(json.dumps(out, ensure_ascii=False, indent=2))
            return 0 if out["status"] == "RECORDED" else 2
        out = show_status(args.request, args.out)
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
