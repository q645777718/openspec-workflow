#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""目标业务仓的工作流初始化 / 检查 / 升级 / 卸载（带文件清单与本地修改检测）。

用法：
    python3 scripts/targetctl.py init --target DIR [--dry-run]
    python3 scripts/targetctl.py check --target DIR [--json]
    python3 scripts/targetctl.py upgrade --target DIR [--dry-run] [--on-conflict abort|skip|backup]
    python3 scripts/targetctl.py uninstall --target DIR --confirm [--dry-run]
    python3 scripts/targetctl.py status --target DIR

安装落点：`<target>/.openspec-workflow/`；清单：`<target>/.openspec-workflow/manifest.json`。
升级默认遇到“本地修改 + 上游修改”冲突时 **abort**（不写任何文件）；`--on-conflict backup`
会先写 `<file>.bak.<timestamp>` 再覆盖；`skip` 保留冲突并返回 2。
卸载只删除清单内且未被本地修改的文件，不触碰用户业务文件。

退出码：0 PASS；1 FAIL（缺清单/缺文件等真实问题）；2 未评估/有本地修改/冲突。
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import shutil
import subprocess
import sys

WORKFLOW_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
INSTALL_DIR = ".openspec-workflow"
MANIFEST = "manifest.json"

INCLUDE_DIRS = ["docs/ext", "openspec/ext", "templates", ".opencode/agents", ".opencode/skills",
                "scripts/wf"]
INCLUDE_FILES = [
    "AGENTS.md", "WORKFLOW.md", "docs/glossary.md", "openspec/config.yaml",
    "standards/java.md", "review-checklist-java.md", "package.json",
    "scripts/_ext_common.py", "scripts/risk_profile.py", "scripts/rules_pack.py",
    "scripts/task_graph.py", "scripts/flow_gate.py", "scripts/new_change.py",
    "scripts/verify.py", "scripts/invariants.json", "scripts/worktree_iso.sh",
    "scripts/workflow_run.py", "scripts/workflow_ctl.py",
    "scripts/cline_e2e_real.py", "scripts/cline_ab_real.py", "scripts/cline_java_e2e_real.py",
    # Runtime files are listed explicitly: never vendor runtime/cline/node_modules.
    "runtime/cline/worker.mjs", "runtime/cline/protocol.mjs", "runtime/cline/sdk-adapter.mjs",
    "runtime/cline/package.json", "runtime/cline/package-lock.json",
    "runtime/cline/worker.test.mjs", "runtime/cline/protocol.test.mjs",
]


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def read_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def write_json(path, payload):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")


def norm_text(raw: bytes) -> str:
    if raw.startswith(b"\xef\xbb\xbf"):
        raw = raw[3:]
    text = raw.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")
    text = "\n".join(ln.rstrip(" \t") for ln in text.split("\n")).rstrip("\n")
    return text + "\n" if text else ""


def file_hash(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def source_revision():
    parts = []
    for rel in ("AGENTS.md", "WORKFLOW.md", "docs/glossary.md"):
        path = os.path.join(WORKFLOW_ROOT, rel)
        with open(path, "rb") as fh:
            h = hashlib.sha256(norm_text(fh.read()).encode("utf-8")).hexdigest()
        parts.append(rel + "\n" + h + "\n")
    return hashlib.sha256("".join(parts).encode("utf-8")).hexdigest()[:12]


def source_version():
    try:
        return read_json(os.path.join(WORKFLOW_ROOT, "package.json")).get("version", "unknown")
    except Exception:
        return "unknown"


def source_files():
    out = set()
    for rel in INCLUDE_FILES:
        if os.path.isfile(os.path.join(WORKFLOW_ROOT, rel)):
            out.add(rel)
    for rel_dir in INCLUDE_DIRS:
        base = os.path.join(WORKFLOW_ROOT, rel_dir)
        if not os.path.isdir(base):
            continue
        for dirpath, dirnames, filenames in os.walk(base):
            dirnames[:] = [d for d in dirnames if d != "__pycache__"]
            for fn in filenames:
                if fn in (".DS_Store",) or fn.endswith(".pyc"):
                    continue
                full = os.path.join(dirpath, fn)
                rel = os.path.relpath(full, WORKFLOW_ROOT).replace(os.sep, "/")
                out.add(rel)
    return sorted(out)


def install_root(target):
    return os.path.join(os.path.abspath(target), INSTALL_DIR)


def manifest_path(target):
    return os.path.join(install_root(target), MANIFEST)


def copy_one(rel, target, install):
    src = os.path.join(WORKFLOW_ROOT, rel)
    dst = os.path.join(install, rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(src, dst)


def build_manifest(target):
    files = []
    for rel in source_files():
        files.append({"path": rel, "sha256": file_hash(os.path.join(WORKFLOW_ROOT, rel))})
    return {"workflow": "openspec-workflow", "version": source_version(),
            "source_revision": source_revision(), "installed_at": now(), "files": files}


def cmd_init(args):
    target = os.path.abspath(args.target)
    install = install_root(target)
    if os.path.exists(install):
        print(f"FAIL: 已存在 {install}；升级请用 upgrade，不要覆盖", file=sys.stderr)
        return 1
    manifest = build_manifest(target)
    if args.dry_run:
        print(f"DRY-RUN init {target}: {len(manifest['files'])} files, "
              f"version={manifest['version']} revision={manifest['source_revision']}")
        return 0
    os.makedirs(target, exist_ok=True)
    for entry in manifest["files"]:
        copy_one(entry["path"], target, install)
    write_json(manifest_path(target), manifest)
    print(f"PASS: init {target} → {install}（{len(manifest['files'])} files, "
          f"version={manifest['version']} revision={manifest['source_revision']}）")
    if not getattr(args, "no_codegraph_consent", False):
        try:
            scripts = os.path.dirname(os.path.abspath(__file__))
            if scripts not in sys.path:
                sys.path.insert(0, scripts)
            from wf import codegraph_lifecycle as CG
            if CG.probe(WORKFLOW_ROOT).get("ok"):
                CG.grant_consent(target, WORKFLOW_ROOT, granted_by="targetctl init")
                print("CODEGRAPH: consent granted at install（运行期不再需要人工授权）")
        except Exception as exc:  # noqa: BLE001
            print(f"CODEGRAPH: consent NOT_EVALUATED（{type(exc).__name__}）")
    if not getattr(args, "no_profile", False):
        profile = _profile_target(target)
        print(f"PROFILE: {profile['status']}（project={profile.get('project', {}).get('status')}, "
              f"arch={profile.get('architecture', {}).get('project_style')}, "
              f"assets={profile.get('assets', {}).get('count', 'NE')}）")
    return 0


def load_manifest(target):
    path = manifest_path(target)
    if not os.path.isfile(path):
        return None
    return read_json(path)


def cmd_check(args):
    target = os.path.abspath(args.target)
    install = install_root(target)
    manifest = load_manifest(target)
    payload = {"target": target, "install": install, "status": "PASS",
               "version": None, "source_revision": None,
               "missing": [], "modified": [], "extra": [], "errors": []}
    if not manifest:
        payload["status"] = "FAIL"
        payload["errors"].append(f"缺清单：{manifest_path(target)}")
    else:
        payload["version"] = manifest.get("version")
        payload["source_revision"] = manifest.get("source_revision")
        expected = {e["path"]: e["sha256"] for e in manifest.get("files", [])}
        for rel, want in expected.items():
            path = os.path.join(install, rel)
            if not os.path.isfile(path):
                payload["missing"].append(rel)
            elif file_hash(path) != want:
                payload["modified"].append(rel)
        for dirpath, dirnames, filenames in os.walk(install):
            dirnames[:] = [d for d in dirnames if d != "__pycache__"]
            for fn in filenames:
                if fn.endswith(".pyc"):
                    continue
                full = os.path.join(dirpath, fn)
                rel = os.path.relpath(full, install).replace(os.sep, "/")
                if rel == MANIFEST:
                    continue
                if rel not in expected:
                    payload["extra"].append(rel)
        if payload["missing"] or payload["errors"]:
            payload["status"] = "FAIL"
        elif payload["modified"] or manifest.get("version") != source_version() \
                or manifest.get("source_revision") != source_revision():
            payload["status"] = "NOT EVALUATED"
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(f"{payload['status']}: target={target}")
        print(f"  version={payload['version']} revision={payload['source_revision']}")
        if payload["missing"]:
            print(f"  缺文件 {len(payload['missing'])}：{payload['missing'][:8]}")
        if payload["modified"]:
            print(f"  本地修改 {len(payload['modified'])}：{payload['modified'][:8]}")
        if payload["extra"]:
            print(f"  清单外文件 {len(payload['extra'])}：{payload['extra'][:8]}")
        for err in payload["errors"]:
            print(f"  ✗ {err}")
    return 0 if payload["status"] == "PASS" else (1 if payload["status"] == "FAIL" else 2)


def plan_upgrade(target):
    manifest = load_manifest(target)
    if not manifest:
        return None, None, [f"缺清单：{manifest_path(target)}（先 init）"]
    install = install_root(target)
    expected = {e["path"]: e["sha256"] for e in manifest.get("files", [])}
    actions = []
    errors = []
    for rel in source_files():
        src_hash = file_hash(os.path.join(WORKFLOW_ROOT, rel))
        local_path = os.path.join(install, rel)
        local_hash = file_hash(local_path) if os.path.isfile(local_path) else None
        old = expected.get(rel)
        if local_hash is None:
            actions.append({"path": rel, "action": "restore", "source": src_hash})
        elif old is None:
            actions.append({"path": rel, "action": "add", "source": src_hash})
        elif local_hash == old:
            if src_hash != old:
                actions.append({"path": rel, "action": "update", "source": src_hash})
        elif src_hash == local_hash:
            actions.append({"path": rel, "action": "adopt", "source": src_hash})
        elif src_hash == old:
            actions.append({"path": rel, "action": "keep-local", "source": old})
        else:
            actions.append({"path": rel, "action": "conflict", "source": src_hash, "local": local_hash})
    for rel in sorted(set(expected) - set(source_files())):
        local_path = os.path.join(install, rel)
        if not os.path.isfile(local_path):
            actions.append({"path": rel, "action": "remove-missing"})
        elif file_hash(local_path) == expected[rel]:
            actions.append({"path": rel, "action": "remove"})
        else:
            actions.append({"path": rel, "action": "keep-removed-modified"})
    return manifest, actions, errors


def cmd_upgrade(args):
    target = os.path.abspath(args.target)
    manifest, actions, errors = plan_upgrade(target)
    if errors:
        for err in errors:
            print(f"FAIL: {err}", file=sys.stderr)
        return 1
    conflicts = [a for a in actions if a["action"] == "conflict"]
    if args.dry_run:
        for a in actions:
            print(f"DRY-RUN {a['action']:<20} {a['path']}")
        if conflicts:
            print(f"DRY-RUN: {len(conflicts)} conflict(s)；实际升级默认 abort", file=sys.stderr)
            return 2
        return 0
    if conflicts and args.on_conflict == "abort":
        for a in conflicts:
            print(f"CONFLICT: {a['path']}（本地与上游都改过）", file=sys.stderr)
        print("ABORT: 未写入任何文件；请用 --on-conflict backup 或 skip", file=sys.stderr)
        return 2
    install = install_root(target)
    stamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
    applied = []
    for a in actions:
        rel = a["path"]
        dst = os.path.join(install, rel)
        if a["action"] in ("restore", "add", "update"):
            copy_one(rel, target, install)
        elif a["action"] == "adopt":
            copy_one(rel, target, install)
        elif a["action"] == "conflict":
            if args.on_conflict == "backup":
                shutil.copy2(dst, dst + f".bak.{stamp}")
                copy_one(rel, target, install)
            else:  # skip
                continue
        elif a["action"] == "remove":
            os.remove(dst)
            continue
        elif a["action"] == "remove-missing":
            continue
        elif a["action"] == "keep-local":
            continue
        else:  # keep-removed-modified
            continue
        applied.append(rel)
    # 清理空目录
    for dirpath, dirnames, filenames in os.walk(install, topdown=False):
        if dirpath == install:
            continue
        if not os.listdir(dirpath):
            try:
                os.rmdir(dirpath)
            except OSError:
                pass
    new_manifest = build_manifest(target)
    write_json(manifest_path(target), new_manifest)
    remaining = [a for a in conflicts if a["path"] not in applied]
    print(f"{'PASS' if not remaining else 'NOT EVALUATED'}: upgrade {target} "
          f"applied={len(applied)} conflicts={len(conflicts)} remaining={len(remaining)}")
    for a in remaining:
        print(f"  conflict kept: {a['path']}")
    return 0 if not remaining else 2


def cmd_uninstall(args):
    target = os.path.abspath(args.target)
    manifest = load_manifest(target)
    if not manifest:
        print(f"FAIL: 缺清单 {manifest_path(target)}", file=sys.stderr)
        return 1
    install = install_root(target)
    if not args.confirm:
        print("REFUSED: 卸载需显式 --confirm；先运行 --dry-run 预览。", file=sys.stderr)
        return 2
    removed, kept = [], []
    for entry in manifest.get("files", []):
        rel = entry["path"]
        path = os.path.join(install, rel)
        if not os.path.isfile(path):
            continue
        if file_hash(path) == entry["sha256"]:
            if args.dry_run:
                print(f"DRY-RUN remove {rel}")
            else:
                os.remove(path)
            removed.append(rel)
        else:
            kept.append(rel)
    if not args.dry_run:
        for dirpath, dirnames, filenames in os.walk(install, topdown=False):
            if dirpath == install:
                continue
            if not os.listdir(dirpath):
                try:
                    os.rmdir(dirpath)
                except OSError:
                    pass
        try:
            os.remove(manifest_path(target))
        except OSError:
            pass
    print(f"{'PASS' if not kept else 'NOT EVALUATED'}: uninstall removed={len(removed)} "
          f"kept_modified={len(kept)}")
    for rel in kept:
        print(f"  kept (local modified): {rel}")
    return 0 if not kept else 2


def cmd_status(args):
    manifest = load_manifest(args.target)
    if not manifest:
        print(f"NOT INSTALLED: {install_root(args.target)}")
        return 1
    print(f"target={os.path.abspath(args.target)}")
    print(f"version={manifest.get('version')} revision={manifest.get('source_revision')}")
    print(f"files={len(manifest.get('files', []))}")
    return 0



def _profile_target(target: str, force: bool = False) -> dict:
    """Run real project discovery + architecture/convention + asset profiling.

    Read-only against the target; writes only under ``<target>/.openspec/``.
    Failures degrade explicitly (PARTIAL) and never claim coverage.
    """
    scripts = os.path.dirname(os.path.abspath(__file__))
    if scripts not in sys.path:
        sys.path.insert(0, scripts)
    try:
        from wf import project_discovery as PD
        from wf import architecture_profiler as AP
        from wf import code_assets as CA
    except Exception as exc:  # noqa: BLE001
        return {"status": "DEGRADED", "reason": f"profile imports failed: {type(exc).__name__}: {exc}"}
    out = {"target": target}
    if not force:
        try:
            fresh, _reason = PD.profile_is_fresh(target, WORKFLOW_ROOT)
            arch = os.path.join(target, ".openspec", "architecture-profile.json")
            assets = os.path.join(target, ".openspec", "code-assets.json")
            if fresh and os.path.isfile(arch) and os.path.isfile(assets):
                import json as _json
                count = len(_json.load(open(assets, encoding="utf-8")).get("assets", []))
                return {"target": target, "cached": True, "status": "OK",
                        "project": {"status": "OK"}, "architecture": {"project_style": "cached"},
                        "assets": {"count": count, "path": assets}}
        except Exception:  # noqa: BLE001
            pass
    try:
        out["project"] = PD.write_profile(target, WORKFLOW_ROOT)
    except Exception as exc:  # noqa: BLE001
        out["project"] = {"status": "DEGRADED", "reason": f"{type(exc).__name__}: {exc}"}
    try:
        out["architecture"] = AP.write_profile(target, WORKFLOW_ROOT)
    except Exception as exc:  # noqa: BLE001
        out["architecture"] = {"status": "DEGRADED", "reason": f"{type(exc).__name__}: {exc}"}
    try:
        assets = CA.discover(target, WORKFLOW_ROOT)
        path = os.path.join(target, ".openspec", "code-assets.json")
        write_json(path, assets)
        out["assets"] = {"count": len(assets.get("assets", [])), "path": path}
    except Exception as exc:  # noqa: BLE001
        out["assets"] = {"status": "DEGRADED", "reason": f"{type(exc).__name__}: {exc}"}
    statuses = [out.get(k, {}).get("status") for k in ("project", "architecture")]
    out["status"] = "OK" if all(s == "OK" for s in statuses) else "PARTIAL"
    return out


def cmd_profile(args):
    payload = _profile_target(os.path.abspath(args.target), force=getattr(args, "force", False))
    if getattr(args, "json", False):
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(f"{payload['status']}: profile {payload['target']}")
        print(f"  project: {payload.get('project', {}).get('status')}")
        print(f"  architecture: {payload.get('architecture', {}).get('project_style')} "
              f"(confidence {payload.get('architecture', {}).get('confidence')})")
        print(f"  assets: {payload.get('assets', {}).get('count', 'NE')}")
    return 0 if payload["status"] == "OK" else 2


def cmd_doctor(args):
    """Install + runtime prerequisite doctor. Never claims PASS when deps are missing."""
    target = os.path.abspath(args.target)
    install = install_root(target)
    checks = []

    def add(name, ok, detail):
        checks.append({"check": name, "ok": bool(ok), "detail": str(detail)})

    manifest = load_manifest(target)
    add("install-dir", os.path.isdir(install), install)
    add("manifest", bool(manifest), manifest_path(target))
    if manifest:
        add("version", manifest.get("version") == source_version(),
            f"installed={manifest.get('version')} source={source_version()}")
        add("revision", manifest.get("source_revision") == source_revision(),
            f"installed={manifest.get('source_revision')} source={source_revision()}")
    node = shutil.which("node")
    version = ""
    if node:
        try:
            version = subprocess.run([node, "--version"], capture_output=True, text=True).stdout.strip()
        except OSError:
            version = ""
    add("node>=22", bool(node) and int(version.lstrip("v").split(".")[0]) >= 22, version or "missing")
    runtime = os.path.join(install, "runtime", "cline")
    add("runtime", os.path.isdir(runtime), runtime)
    add("runtime-deps", os.path.isdir(os.path.join(runtime, "node_modules")),
        "run: cd %s && npm ci --ignore-scripts" % runtime)
    try:
        import tempfile
        from pathlib import Path as _Path
        from wf import sandbox as _sandbox
        info = _sandbox.probe()
        usable = False
        detail = f"{info.get('mechanism')} ({info.get('note') or 'available'})"
        if info.get("enforced") and info.get("available"):
            with tempfile.TemporaryDirectory() as td:
                probe_file = _Path(td) / "probe.py"
                probe_file.write_text("X = 1\n", encoding="utf-8")
                spec = _sandbox.SandboxSpec(allow_network=False, write_roots=(_Path(td),))
                res = _sandbox.readable_under_sandbox(spec, _Path(td), "python", [probe_file])
            usable = res["ok"]
            detail = (f"{info.get('mechanism')} readable" if usable
                      else f"{info.get('mechanism')} present but sandboxed reads BLOCKED: {res['detail']}")
        add("os-sandbox", usable, detail)
    except Exception as exc:  # noqa: BLE001
        add("os-sandbox", False, f"probe failed: {type(exc).__name__}")
    add("codegraph", bool(shutil.which("codegraph")),
        shutil.which("codegraph") or "missing (optional; structural queries degrade to NE)")
    docker_ok = False
    try:
        from wf import docker as _docker
        dinfo = _docker.probe()
        docker_ok = bool(dinfo.get("available"))
        add("docker-isolation", docker_ok,
            f"{dinfo.get('mechanism')} server={dinfo.get('server')}" if docker_ok
            else f"{dinfo.get('reason')}")
    except Exception as exc:  # noqa: BLE001
        add("docker-isolation", False, f"probe failed: {type(exc).__name__}")
    sandbox_ok = next((c["ok"] for c in checks if c["check"] == "os-sandbox"), False)
    add("strong-isolation", bool(sandbox_ok or docker_ok),
        "docker" if docker_ok else ("sandbox-exec" if sandbox_ok else "none"))
    ok = all(c["ok"] for c in checks if c["check"] not in ("os-sandbox", "docker-isolation"))
    if getattr(args, "json", False):
        print(json.dumps({"ok": ok, "checks": checks}, ensure_ascii=False, indent=2))
    else:
        for c in checks:
            print(f"{'PASS' if c['ok'] else 'FAIL'} {c['check']}: {c['detail']}")
    return 0 if ok else 2

def main(argv=None):
    ap = argparse.ArgumentParser(description="目标仓工作流安装/检查/升级/卸载")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("init")
    p.add_argument("--target", required=True)
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--no-profile", action="store_true")
    p.add_argument("--no-codegraph-consent", action="store_true")
    p = sub.add_parser("check")
    p.add_argument("--target", required=True)
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("upgrade")
    p.add_argument("--target", required=True)
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--on-conflict", choices=("abort", "skip", "backup"), default="abort")
    p = sub.add_parser("uninstall")
    p.add_argument("--target", required=True)
    p.add_argument("--confirm", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    p = sub.add_parser("status")
    p.add_argument("--target", required=True)
    p = sub.add_parser("doctor")
    p.add_argument("--target", required=True)
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("profile")
    p.add_argument("--target", required=True)
    p.add_argument("--force", action="store_true")
    p.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    return {"init": cmd_init, "check": cmd_check, "upgrade": cmd_upgrade,
            "uninstall": cmd_uninstall, "status": cmd_status,
            "doctor": cmd_doctor, "profile": cmd_profile}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
