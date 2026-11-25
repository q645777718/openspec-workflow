#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""人工审批的宿主身份验证器。

模式：
- none:     不验证；identity_verified=false（仅记录自述 reviewer）
- hmac:     共享密钥 HMAC-SHA256 签名（webhook 风格），token 绑定 request/gate/decision
- command:  外部验证器（stdin 收 token JSON，stdout 返回 claims）；用于 OIDC / GitHub / Slack 适配
- oidc / github: command 的别名，必须提供 INTENT_GATE_IDENTITY_CMD

安全约束：
- 不读取/打印任何密钥值；HMAC 密钥只从环境变量读取；
- token 必须绑定 request_sha256、gate、decision，并带过期时间与 nonce；
- 验证失败或模式不明确时失败关闭，不降级为“自述通过”。
"""

from __future__ import annotations

import datetime
import hashlib
import hmac
import json
import os
import subprocess
import sys

HMAC_SECRET_ENV = "INTENT_GATE_HMAC_SECRET"
HMAC_TOKEN_VERSION = "gate-identity-v1"
NONCE_FILE = "identity-nonces.json"


def _now() -> datetime.datetime:
    return datetime.datetime.now(datetime.timezone.utc)


def _parse_iso(value) -> datetime.datetime | None:
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        return datetime.datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError:
        return None


def _canonical(payload: dict) -> str:
    return json.dumps(payload, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False)


def sign_payload(payload: dict, secret: str) -> str:
    """供 token 签发方/测试使用；不用于运行器内部落盘。"""
    body = {k: v for k, v in payload.items() if k != "signature"}
    return hmac.new(secret.encode("utf-8"), _canonical(body).encode("utf-8"),
                    hashlib.sha256).hexdigest()


def _problem(msg: str) -> dict:
    return {"verified": False, "problems": [msg], "identity": {}}


def _check_claims(claims: dict, request_sha256: str, gate: str, decision: str,
                  runner: str) -> list[str]:
    problems = []
    if claims.get("request_sha256") != request_sha256:
        problems.append("identity.request_sha256 与当前审批请求不一致")
    if claims.get("gate") != gate:
        problems.append("identity.gate 与本次 gate 不一致")
    if claims.get("decision") != decision:
        problems.append("identity.decision 与本次决定不一致")
    reviewer = str(claims.get("reviewer") or "").strip()
    reviewer_id = str(claims.get("reviewer_id") or "").strip()
    if not reviewer or not reviewer_id:
        problems.append("identity 缺 reviewer / reviewer_id")
    if runner and reviewer in (runner, reviewer_id):
        problems.append("identity.reviewer 等于 runner")
    if runner and reviewer_id == runner:
        problems.append("identity.reviewer_id 等于 runner")
    expires = _parse_iso(claims.get("expires_at"))
    if expires is None:
        problems.append("identity.expires_at 缺失或非 ISO-8601")
    elif expires <= _now():
        problems.append("identity token 已过期")
    issued = _parse_iso(claims.get("issued_at"))
    if issued is not None and issued > _now() + datetime.timedelta(minutes=5):
        problems.append("identity.issued_at 在未来（时钟偏移过大）")
    return problems


class NonceStoreError(ValueError):
    pass


def _used_nonces(out_dir: str) -> set[str]:
    path = os.path.join(out_dir, NONCE_FILE)
    if not os.path.isfile(path):
        return set()
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError) as exc:
        raise NonceStoreError(f"nonce 台账不可读：{exc}")
    used = data.get("used") if isinstance(data, dict) else None
    if not isinstance(used, list):
        raise NonceStoreError("nonce 台账形状非法")
    return set(str(x) for x in used)


def _record_nonce(out_dir: str, nonce_hash: str):
    path = os.path.join(out_dir, NONCE_FILE)
    used = sorted(_used_nonces(out_dir) | {nonce_hash})
    os.makedirs(out_dir, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(json.dumps({"used": used}, ensure_ascii=False, indent=2) + "\n")


def verify_hmac(token: dict, request_sha256: str, gate: str, decision: str,
                runner: str, out_dir: str) -> dict:
    secret = os.environ.get(HMAC_SECRET_ENV)
    if not secret:
        return _problem(f"缺 {HMAC_SECRET_ENV}（不会回退为自述批准）")
    if token.get("token_version") != HMAC_TOKEN_VERSION:
        return _problem(f"token_version 须为 {HMAC_TOKEN_VERSION}")
    signature = token.get("signature")
    if not isinstance(signature, str) or not signature:
        return _problem("token 缺 signature")
    want = sign_payload(token, secret)
    if not hmac.compare_digest(signature, want):
        return _problem("HMAC 签名不匹配")
    problems = _check_claims(token, request_sha256, gate, decision, runner)
    nonce = str(token.get("nonce") or "").strip()
    if not nonce:
        problems.append("token 缺 nonce（无法防重放）")
    nonce_hash = hashlib.sha256(nonce.encode()).hexdigest() if nonce else ""
    try:
        if nonce_hash and nonce_hash in _used_nonces(out_dir):
            problems.append("nonce 已使用（重放）")
    except NonceStoreError as exc:
        problems.append(str(exc))
    if problems:
        return {"verified": False, "problems": problems, "identity": {}}
    _record_nonce(out_dir, nonce_hash)
    return {
        "verified": True,
        "problems": [],
        "identity": {
            "verified": True,
            "source": "hmac",
            "verified_by": "intent_gate.hmac",
            "reviewer": token.get("reviewer"),
            "reviewer_id": token.get("reviewer_id"),
            "request_sha256": request_sha256,
            "gate": gate,
            "decision": decision,
            "issued_at": token.get("issued_at"),
            "expires_at": token.get("expires_at"),
            "nonce_sha256": nonce_hash,
        },
    }


def verify_command(token: dict, request_sha256: str, gate: str, decision: str,
                   runner: str, cmd: str, out_dir: str) -> dict:
    if not cmd.strip():
        return _problem("command 验证器需要 INTENT_GATE_IDENTITY_CMD")
    try:
        proc = subprocess.run(cmd, shell=True, input=json.dumps(token, ensure_ascii=False),
                              capture_output=True, text=True, timeout=30)
    except subprocess.SubprocessError as exc:
        return _problem(f"identity 验证命令失败：{type(exc).__name__}")
    if proc.returncode != 0:
        return _problem(f"identity 验证命令 exit={proc.returncode}")
    try:
        claims = json.loads(proc.stdout)
    except json.JSONDecodeError:
        return _problem("identity 验证命令输出不是 JSON")
    if claims.get("verified") is not True:
        return _problem("identity 验证命令返回 verified!=true")
    problems = _check_claims(claims, request_sha256, gate, decision, runner)
    nonce = str(claims.get("nonce") or token.get("nonce") or "").strip()
    nonce_hash = hashlib.sha256(nonce.encode()).hexdigest() if nonce else ""
    if not nonce:
        problems.append("command 验证器缺 nonce（无法防重放）")
    try:
        if nonce_hash and nonce_hash in _used_nonces(out_dir):
            problems.append("nonce 已使用（重放）")
    except NonceStoreError as exc:
        problems.append(str(exc))
    if problems:
        return {"verified": False, "problems": problems, "identity": {}}
    if nonce_hash:
        _record_nonce(out_dir, nonce_hash)
    return {
        "verified": True,
        "problems": [],
        "identity": {
            "verified": True,
            "source": claims.get("source") or "command",
            "verified_by": claims.get("verified_by") or "intent_gate.command",
            "reviewer": claims.get("reviewer"),
            "reviewer_id": claims.get("reviewer_id"),
            "request_sha256": request_sha256,
            "gate": gate,
            "decision": decision,
            "issued_at": claims.get("issued_at"),
            "expires_at": claims.get("expires_at"),
            "nonce_sha256": nonce_hash,
        },
    }


def verify(verifier: str, token_path: str, request_sha256: str, gate: str,
           decision: str, runner: str, out_dir: str,
           cmd: str = "") -> dict:
    verifier = (verifier or "none").strip().lower()
    if verifier == "none":
        if token_path:
            return _problem("提供了 identity token 但 verifier=none；拒绝静默忽略")
        return {"verified": False, "problems": [], "identity": {
            "verified": False, "source": "none", "verified_by": None,
            "reviewer": None, "reviewer_id": None,
            "request_sha256": request_sha256, "gate": gate,
            "decision": decision,
        }}
    if verifier in ("oidc", "github"):
        verifier = "command"
        cmd = cmd or os.environ.get("INTENT_GATE_IDENTITY_CMD") or ""
        if not cmd:
            return _problem(f"{verifier} 模式需要 INTENT_GATE_IDENTITY_CMD")
    if verifier not in ("hmac", "command"):
        return _problem(f"未知 identity verifier {verifier!r}")
    if not token_path or not os.path.isfile(token_path):
        return _problem("缺 identity token 文件")
    try:
        with open(token_path, encoding="utf-8") as fh:
            token = json.load(fh)
    except (OSError, ValueError) as exc:
        return _problem(f"identity token 不可读：{exc}")
    if not isinstance(token, dict):
        return _problem("identity token 须为 JSON 对象")
    if verifier == "hmac":
        return verify_hmac(token, request_sha256, gate, decision, runner, out_dir)
    return verify_command(token, request_sha256, gate, decision, runner,
                          cmd or os.environ.get("INTENT_GATE_IDENTITY_CMD") or "",
                          out_dir)
