"""Model price table and conservative cost accounting.

Money is only ever derived from (a) an explicit, versioned price table or
(b) an explicitly marked conservative per-call cap. A model with no price is
recorded as *unpriced*, never as a fabricated zero cost.
"""

from __future__ import annotations

import json
from pathlib import Path

DEFAULT_PATH = Path(__file__).resolve().parents[2] / "openspec" / "ext" / "pricing.json"


def load(root: Path | str | None = None) -> dict:
    path = Path(root) / "openspec" / "ext" / "pricing.json" if root else DEFAULT_PATH
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {"version": "", "source": "unset", "currency": "USD", "models": {}}
    payload.setdefault("version", "")
    payload.setdefault("source", "unset")
    payload.setdefault("models", {})
    return payload


def key_for(provider: str, model: str) -> str:
    return f"{provider}/{model}" if provider else model


def price_for(price_table: dict, provider: str, model: str) -> dict | None:
    models = price_table.get("models") or {}
    return models.get(key_for(provider, model)) or models.get(model)


def cost_for_usage(price: dict | None, input_tokens: int, output_tokens: int) -> float | None:
    if not price:
        return None
    in_rate = float(price.get("input_per_1m", 0.0) or 0.0)
    out_rate = float(price.get("output_per_1m", 0.0) or 0.0)
    return (input_tokens / 1_000_000.0) * in_rate + (output_tokens / 1_000_000.0) * out_rate


def cost_source(price_table: dict, price: dict | None) -> str:
    if not price:
        return ""
    version = price_table.get("version") or "unversioned"
    source = price_table.get("source") or "unset"
    return f"pricing:{source}@{version}"
