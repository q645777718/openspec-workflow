#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ZCode / DeepSeek 模型适配器：从 stdin 读 prompt，输出模型原始文本。

用途：作为 `run_blind.py` 的 `INTENT_MODEL_CMD`，把 ZCode 中已配置的
Anthropic 兼容 provider（默认 name=deepseek）当作真实模型运行入口。

安全约束：
- 只从本地 ZCode 配置或环境变量读取调用方式；**从不打印 / 记录 API Key**；
- 错误信息会脱敏（sk-… / Bearer … 替换为 [REDACTED]）；
- 不读取标签、答案键、评分卡；只读 stdin 与 provider 配置。

配置（环境变量优先）：
    INTENT_ZCODE_CONFIG     默认 ~/.zcode/v2/config.json
    INTENT_ZCODE_PROVIDER   provider name，默认 deepseek（不区分大小写）
    INTENT_ZCODE_MODEL      默认取该 provider 的第一个模型
    INTENT_ZCODE_BASE_URL   覆盖 baseURL（必须是 https）
    INTENT_ZCODE_API_KEY    覆盖 apiKey（不落盘、不打印）
    INTENT_ZCODE_CA_BUNDLE  可选：自定义 CA bundle（内网代理时使用）
    INTENT_MODEL_MAX_TOKENS 默认 1200
    INTENT_MODEL_TEMPERATURE 默认 0
    INTENT_MODEL_TIMEOUT    默认 120

用法：
    echo '<prompt>' | python3 eval/intent/runner/zcode_model_adapter.py
    python3 eval/intent/runner/zcode_model_adapter.py --info   # 只打印非敏感配置

退出码：0 成功；1 调用失败；2 配置错误。
"""

from __future__ import annotations

import argparse
import json
import os
import re
import ssl
import sys
import urllib.error
import urllib.parse
import urllib.request

DEFAULT_CONFIG = os.path.expanduser("~/.zcode/v2/config.json")
ANTHROPIC_VERSION = "2023-06-01"
SECRET_RE = re.compile(r"(sk-[A-Za-z0-9_\-]{8,}|Bearer\s+[A-Za-z0-9._\-]{8,})")


def redact(text: str) -> str:
    return SECRET_RE.sub("[REDACTED]", text)


def _read_json(path: str) -> dict:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def resolve_provider(config_path: str, provider_name: str) -> dict:
    # 纯环境变量模式：沙箱内不能读 ~/.zcode，由外层包装器注入
    env_key = os.environ.get("INTENT_ZCODE_API_KEY")
    env_base = os.environ.get("INTENT_ZCODE_BASE_URL")
    env_model = os.environ.get("INTENT_ZCODE_MODEL")
    if env_key and env_base and env_model:
        return {
            "provider_id": "env",
            "provider_name": "env",
            "kind": "anthropic",
            "base_url": env_base.rstrip("/"),
            "model": env_model,
            "api_key": env_key,
        }
    cfg = _read_json(config_path)
    providers = cfg.get("provider") or {}
    wanted = (provider_name or "deepseek").strip().lower()
    for pid, p in providers.items():
        name = str(p.get("name") or "").strip().lower()
        if name == wanted or pid.lower() == wanted:
            options = p.get("options") or {}
            models = list((p.get("models") or {}).keys())
            model = os.environ.get("INTENT_ZCODE_MODEL") or (models[0] if models else "")
            base_url = os.environ.get("INTENT_ZCODE_BASE_URL") or options.get("baseURL") or ""
            api_key = os.environ.get("INTENT_ZCODE_API_KEY") or options.get("apiKey") or ""
            if not base_url:
                raise ValueError("provider 缺少 baseURL")
            if not api_key:
                raise ValueError("provider 缺少 apiKey（也不会打印）")
            if not model:
                raise ValueError("provider 缺少模型")
            return {
                "provider_id": pid,
                "provider_name": p.get("name"),
                "kind": p.get("kind"),
                "base_url": base_url.rstrip("/"),
                "model": model,
                "api_key": api_key,
            }
    raise ValueError(f"配置中找不到 provider name={provider_name!r}")


def info_payload(provider: dict) -> dict:
    u = urllib.parse.urlsplit(provider["base_url"])
    return {
        "provider_id": provider["provider_id"][:8] + "…",
        "provider_name": provider["provider_name"],
        "kind": provider["kind"],
        "endpoint": f"{u.scheme}://{u.hostname}{u.path}",
        "model": provider["model"],
        "api_key_present": bool(provider["api_key"]),
        "ca_bundle": _ssl_context()[1],
    }


def build_payload(model: str, prompt: str) -> dict:
    return {
        "model": model,
        "max_tokens": int(os.environ.get("INTENT_MODEL_MAX_TOKENS") or 1200),
        "temperature": float(os.environ.get("INTENT_MODEL_TEMPERATURE") or 0),
        "messages": [{"role": "user", "content": prompt}],
    }


def _ssl_context():
    """选择可用的 CA bundle。

    优先级：INTENT_ZCODE_CA_BUNDLE > certifi > 系统 bundle > Python 默认。
    ZCode 的内网代理 CA 可用 INTENT_ZCODE_CA_BUNDLE 显式指定（只读公钥证书）。
    """
    env_bundle = os.environ.get("INTENT_ZCODE_CA_BUNDLE")
    if env_bundle:
        return ssl.create_default_context(cafile=env_bundle), env_bundle
    candidates = []
    try:
        import certifi  # type: ignore
        candidates.append(certifi.where())
    except Exception:  # noqa: BLE001
        pass
    candidates += ["/etc/ssl/cert.pem", "/etc/ssl/certs/ca-certificates.crt",
                   "/usr/local/etc/openssl/cert.pem"]
    for path in candidates:
        if path and os.path.isfile(path):
            return ssl.create_default_context(cafile=path), path
    return ssl.create_default_context(), None


def _post(url: str, payload: dict, key: str, timeout: int,
          bearer: bool = False) -> tuple[int, str, str]:
    headers = {
        "content-type": "application/json",
        "anthropic-version": ANTHROPIC_VERSION,
    }
    if bearer:
        headers["authorization"] = f"Bearer {key}"
    else:
        headers["x-api-key"] = key
    req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"),
                                 method="POST", headers=headers)
    ctx, _bundle = _ssl_context()
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
            return resp.status, resp.read().decode("utf-8", "replace"), ""
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", "replace")[:4000]
        return exc.code, "", f"HTTP {exc.code}: {body}"
    except Exception as exc:  # noqa: BLE001 - never fake output
        return 0, "", f"{type(exc).__name__}: {exc}"


def extract_text(body: str) -> str:
    data = json.loads(body)
    if isinstance(data, dict):
        content = data.get("content")
        if isinstance(content, list):
            texts = [c.get("text") for c in content
                     if isinstance(c, dict) and isinstance(c.get("text"), str)]
            if texts:
                return "".join(texts)
            # 只返回 thinking 时（如 max_tokens 过小）至少保留可追溯内容
            thoughts = []
            for c in content:
                if not isinstance(c, dict):
                    continue
                for key in ("thinking", "reasoning_content", "reasoning"):
                    if isinstance(c.get(key), str):
                        thoughts.append(c[key])
                        break
            if thoughts:
                return "".join(thoughts)
        for key in ("output", "text", "response"):
            if isinstance(data.get(key), str):
                return data[key]
        choices = data.get("choices")
        if isinstance(choices, list) and choices:
            first = choices[0] or {}
            msg = first.get("message") or {}
            if isinstance(msg.get("content"), str):
                return msg["content"]
            if isinstance(msg.get("reasoning_content"), str):
                return msg["reasoning_content"]
    raise ValueError("响应中找不到文本内容")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="ZCode/DeepSeek 模型适配器")
    ap.add_argument("--info", action="store_true", help="只打印非敏感配置")
    args = ap.parse_args(argv)

    config_path = os.path.expanduser(
        os.environ.get("INTENT_ZCODE_CONFIG") or DEFAULT_CONFIG)
    provider_name = os.environ.get("INTENT_ZCODE_PROVIDER") or "deepseek"
    try:
        provider = resolve_provider(config_path, provider_name)
    except (OSError, ValueError) as exc:
        print(f"zcode-adapter: 配置错误：{exc}", file=sys.stderr)
        return 2

    if args.info:
        print(json.dumps(info_payload(provider), ensure_ascii=False, indent=2))
        return 0

    prompt = sys.stdin.read()
    if not prompt.strip():
        print("zcode-adapter: stdin 为空", file=sys.stderr)
        return 2
    url = provider["base_url"] + "/v1/messages"
    payload = build_payload(provider["model"], prompt)
    timeout = int(os.environ.get("INTENT_MODEL_TIMEOUT") or 120)

    status, body, err = _post(url, payload, provider["api_key"], timeout)
    if status in (401, 403):
        status, body, err = _post(url, payload, provider["api_key"], timeout, bearer=True)
    if err:
        print(redact(f"zcode-adapter: 调用失败：{err}"), file=sys.stderr)
        return 1
    try:
        text = extract_text(body)
    except (json.JSONDecodeError, ValueError) as exc:
        print(redact(f"zcode-adapter: 响应不可解析：{exc}；body={body[:500]}"),
              file=sys.stderr)
        return 1
    sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
