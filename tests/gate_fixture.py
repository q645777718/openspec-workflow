#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""测试夹具：为 change 记录「该阶段全部必需决策已获批」。

**诚实边界**：这里写入的是**合成批准**，不代表真实人工裁决。它只用于
「本用例关心的不是 HITL，但需要门禁放行」的场景。

HITL 本身的验收（未初始化即阻断、缺决策即阻断、防篡改）见
``tests/test_hitl_hard_gate.py``——那里不使用本夹具。
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from wf.decision import (  # noqa: E402
    DecisionBroker,
    default_registry,
    open_policy,
    open_store,
    write_config,
)


def _spec(decision_type: str, phase: str) -> dict:
    return {
        "decision_type": decision_type,
        "phase": str(phase),
        "task_id": "",
        "expert_role": "product-manager",
        "title": f"夹具批准 {decision_type}",
        "question": f"是否批准 {decision_type}？（测试夹具，非真实裁决）",
        "options": [
            {"option_id": "yes", "label": "批准"},
            {"option_id": "no", "label": "拒绝"},
        ],
        "recommended_option": "yes",
        "recommendation_reason": "测试夹具",
        # L3 决策必须哈希绑定（否则 broker 拒绝响应）。这里用固定值：
        # require_decisions_ok 以空哈希调用 evaluate，_approval_problem 仅在
        # 调用方传非空哈希时才做漂移比对，所以不会误判 stale。
        "input_hash": "fixture-input-hash",
        "gate_hash": "fixture-gate-hash",
    }


def approve_phase(change: Path | str, phase: str | int, *, host: str = "terminal") -> list[str]:
    """把 ``phase`` 的全部必需决策类型记为 APPROVED；返回已批准的类型列表。"""
    change = Path(change)
    config = write_config(change, host=host, phase_requirements_mode="all")
    store = open_store(change, config)
    policy = open_policy(config)
    adapter = default_registry().route(host)
    broker = DecisionBroker(store, policy, adapter, run_id="fixture",
                            change_id=change.name, host=host)

    approved: list[str] = []
    for decision_type in policy.phase_requirements_for(str(phase)):
        result = broker.submit(_spec(decision_type, str(phase)), context={})
        challenge = result["record"]["presentation"]["challenge"]
        broker.respond(
            result["decision_id"],
            action="accept",
            responder="fixture",
            source="terminal",
            challenge=challenge,
            attestation={"adapter": "terminal", "trust": "terminal"},
        )
        approved.append(decision_type)
    return approved


def approve_all_phases(change: Path | str, *, host: str = "terminal") -> dict[str, list[str]]:
    """把 S0..S6 全部阶段的必需决策都记为 APPROVED（一次性夹具）。"""
    from wf.decision import DecisionPolicy

    policy = DecisionPolicy()
    out: dict[str, list[str]] = {}
    for phase in ("0", "1", "2", "3", "4", "5", "6"):
        need = policy.phase_requirements_for(phase)
        if need:
            out[phase] = approve_phase(change, phase, host=host)
    return out
