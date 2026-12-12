"""Decision Broker: create, present, dedupe, order and answer decision requests."""

from __future__ import annotations

import datetime
import secrets

from ..errors import Rejected
from ..audit import file_lock
from . import state as STATE
from .model import (ACTION_TO_STATUS, ACTIVE_STATUSES, APPROVED_STATUSES,
                    DecisionOption, DecisionRequest, DecisionResponse,
                    DecisionStatus, ResponseAction, new_id, now_iso, sha256_canon)
from .policy import DecisionPolicy
from .spi import HostInteractionAdapter
from .store import DecisionStore

S = DecisionStatus


def _parse_iso(value: str | None) -> datetime.datetime | None:
    if not value:
        return None
    try:
        return datetime.datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(
            tzinfo=datetime.timezone.utc)
    except ValueError:
        return None


def default_options(recommended: str = "", reason: str = "",
                    options: list[dict] | None = None) -> list[DecisionOption]:
    out: list[DecisionOption] = []
    if options:
        for raw in options:
            out.append(DecisionOption.from_dict(raw))
    if not out:
        out = [
            DecisionOption("recommended", "接受推荐方案", reason,
                           is_recommended=True),
            DecisionOption("alternative", "选择其他方案", "由用户给出替代方案"),
            DecisionOption("reject", "拒绝", "拒绝当前方案并停止/回流"),
            DecisionOption("research", "要求重新调研", "专家重新执行调研后再次请求"),
        ]
    if recommended:
        found = next((o for o in out if o.option_id == recommended), None)
        if found is None:
            out.insert(0, DecisionOption(recommended, recommended, "专家推荐",
                                         is_recommended=True))
            found = out[0]
        for o in out:
            o.is_recommended = (o.option_id == recommended)
    elif not any(o.is_recommended for o in out):
        out[0].is_recommended = True
    return out


class DecisionBroker:
    def __init__(self, store: DecisionStore, policy: DecisionPolicy,
                 adapter: HostInteractionAdapter, *, run_id: str, change_id: str,
                 host: str | None = None):
        self.store = store
        self.policy = policy
        self.adapter = adapter
        self.run_id = run_id
        self.change_id = change_id
        self.host = host or getattr(adapter, "host_id", "unknown")

    # ------------------------------------------------------------------ create
    def submit(self, spec: dict, context: dict | None = None) -> dict:
        decision_type = str(spec.get("decision_type") or "")
        phase = str(spec.get("phase") or "")
        resolved = self.policy.resolve(decision_type, context or {})
        level = resolved.level
        task_id = str(spec.get("task_id") or "")
        title = str(spec.get("title") or resolved.title)
        question = str(spec.get("question") or "")
        if not question:
            raise Rejected("decision request needs a question")

        if level == "L1":
            record = self._new_request(spec, resolved, level, task_id, title, question)
            record.status = S.APPLIED.value
            record.auto = True
            record.history.append({"at": now_iso(), "from": S.PENDING.value,
                                   "to": S.APPLIED.value, "reason": "L1 auto decision",
                                   "actor": "policy-engine"})
            record.options = default_options("auto", "L1: expert may decide")
            record.recommended_option = "auto"
            self.store.save(record, event="decision-auto")
            return {"status": "AUTO", "record": record.to_dict(), "level": "L1"}

        candidate = self._new_request(spec, resolved, level, task_id, title, question)
        # Reject bundled multi-dimension scopes before persist/present.
        from . import dispatch as _disp
        prior_presentation = dict(candidate.presentation or {})
        prior_presentation.update(dict(spec.get("presentation") or {}))
        _disp.validate_clarification_atomicity(
            [o.to_dict() for o in (candidate.options or [])],
            prior_presentation,
        )
        fingerprint = candidate.fingerprint()
        # Cross-process dedupe: two experts may submit the same decision at the
        # same time. The lock makes "find or create" atomic per change.
        with file_lock(self.store.root / "broker.lock"):
            existing = self._find_by_fingerprint(fingerprint)
            if existing is not None:
                return {"status": ("DEDUPED_APPROVED" if existing.is_approved() else "DEDUPED"),
                        "decision_id": existing.decision_id,
                        "record": existing.to_dict(), "level": existing.decision_level}

            candidate.expires_at = _expiry(level, spec.get("expires_in_seconds"),
                                           self.policy)
            # Merge caller presentation (saved_for_approval / accepted_scope /
            # boundary / record_kind) with challenge envelope fields.
            prior = prior_presentation
            candidate.presentation = {
                **prior,
                "challenge": secrets.token_hex(16),
                "adapter": self.adapter.host_id,
                "host": self.host,
                "capability": self.adapter.probe().level,
            }
            candidate.host = self.host
            candidate.adapter = self.adapter.host_id
            candidate.status = S.PENDING.value
            candidate.history.append({"at": now_iso(), "from": S.PENDING.value,
                                      "to": S.PENDING.value, "reason": "created",
                                      "actor": "broker"})
            self.store.save(candidate, event="decision-created")

        envelope = self.adapter.present(candidate, self.store,
                                        candidate.presentation["challenge"])
        STATE.transition(candidate, S.PRESENTED.value,
                         reason="presented via " + self.adapter.host_id, actor="broker")
        self.store.save(candidate)
        return {
            "status": "PRESENTED",
            "decision_id": candidate.decision_id,
            "level": level,
            "record": candidate.to_dict(),
            "envelope": envelope.to_dict() if hasattr(envelope, "to_dict") else envelope,
            "brief": brief(candidate),
        }

    def _new_request(self, spec: dict, resolved, level: str, task_id: str,
                     title: str, question: str) -> DecisionRequest:
        options = default_options(
            str(spec.get("recommended_option") or spec.get("recommended") or ""),
            str(spec.get("recommendation_reason") or ""),
            spec.get("options"))
        recommended = next((o.option_id for o in options if o.is_recommended), "")
        return DecisionRequest(
            decision_id=str(spec.get("decision_id") or new_id()),
            run_id=self.run_id,
            change_id=self.change_id,
            phase=str(spec.get("phase") or ""),
            task_id=task_id,
            expert_role=str(spec.get("expert_role") or ""),
            decision_type=resolved.decision_type,
            decision_level=level,
            title=title,
            question=question,
            recommended_option=recommended,
            recommendation_reason=str(spec.get("recommendation_reason") or ""),
            why_human=resolved.why_human,
            options=options,
            tradeoffs=[str(x) for x in spec.get("tradeoffs") or []],
            risks=[str(x) for x in spec.get("risks") or []],
            evidence_refs=[str(x) for x in spec.get("evidence_refs") or []],
            affected_tasks=[str(x) for x in spec.get("affected_tasks") or []],
            blocks_phases=[str(x) for x in spec.get("blocks_phases") or []],
            input_hash=str(spec.get("input_hash") or ""),
            gate_hash=str(spec.get("gate_hash") or ""),
            depends_on=[str(x) for x in spec.get("depends_on") or []],
            presentation=dict(spec.get("presentation") or {}),
            supersedes=str(spec.get("supersedes") or ""),
        )

    def _find_by_fingerprint(self, fingerprint: str) -> DecisionRequest | None:
        for record in self.store.find(change_id=self.change_id):
            if record.status in ACTIVE_STATUSES | APPROVED_STATUSES \
                    and record.fingerprint() == fingerprint:
                return record
        return None

    # ----------------------------------------------------------------- respond
    def respond(self, decision_id: str, *, action: str, responder: str,
                source: str, option_id: str = "", comment: str = "",
                reason: str = "", challenge: str = "", nonce: str = "",
                identity_verified: bool = False,
                attestation: dict | None = None) -> dict:
        record = self.store.load(decision_id)
        if record is None:
            raise Rejected(f"unknown decision {decision_id}")
        if record.status in {S.EXPIRED.value, S.CANCELLED.value, S.INVALIDATED.value}:
            raise Rejected(f"decision {decision_id} is {record.status}; response refused")
        if record.status not in ACTIVE_STATUSES | APPROVED_STATUSES:
            raise Rejected(f"decision {decision_id} is already {record.status}")

        expected = (record.presentation or {}).get("challenge")
        if record.decision_level == "L3" and not challenge:
            raise Rejected("L3 response must echo the challenge")
        if expected and challenge and challenge != expected:
            raise Rejected("decision challenge mismatch (stale or injected response)")
        if expected and not challenge and source in ("native-tool", "host-bridge"):
            raise Rejected("host-sourced response must echo the challenge")

        attestation = dict(attestation or {})
        attested_adapter = str(attestation.get("adapter") or record.adapter)
        if self.policy.adapter_match_required(record.decision_level):
            if attested_adapter != record.adapter:
                raise Rejected(
                    f"adapter mismatch: presented by {record.adapter!r}, "
                    f"response claims {attested_adapter!r}")
            attestation["adapter"] = attested_adapter

        if self.policy.hash_binding_required(record.decision_level):
            if not record.input_hash or not record.gate_hash:
                raise Rejected("L3 decision is not hash-bound; refusing response")

        expires = _parse_iso(record.expires_at)
        now = datetime.datetime.now(datetime.timezone.utc)
        if expires and now > expires:
            STATE.transition(record, S.EXPIRED.value, reason="expired before response",
                             actor="broker")
            self.store.save(record, event="decision-expired")
            raise Rejected(f"decision {decision_id} expired at {record.expires_at}")

        # Bind structured business value from the *chosen* option — never from
        # request-level recommended presentation.accepted_scope.
        chosen_scope: dict = {}
        chosen_kind = ""
        chosen_boundary: dict = {}
        if action in ("choose", "accept") and option_id:
            opt = record.option(option_id)
            if opt is not None:
                if isinstance(opt.accepted_scope, dict) and opt.accepted_scope:
                    chosen_scope = dict(opt.accepted_scope)
                if getattr(opt, "record_kind", None):
                    chosen_kind = str(opt.record_kind)
                if isinstance(getattr(opt, "boundary", None), dict) and opt.boundary:
                    chosen_boundary = dict(opt.boundary)

        response = DecisionResponse(
            decision_id=decision_id,
            action=action,
            responder=responder,
            source=source,
            option_id=option_id,
            comment=comment,
            reason=reason,
            nonce=nonce or secrets.token_hex(8),
            # 与 store.verify 的 challenge 绑定口径对齐：presentation 期望了 challenge 时，
            # 非宿主源（terminal/CLI）缺 challenge 则回填 expected，避免「一次被允许的写使审计库不可验」。
            challenge=challenge or expected or "",
            identity_verified=bool(identity_verified),
            attestation=attestation,
            accepted_scope=chosen_scope,
            record_kind=chosen_kind,
            boundary=chosen_boundary,
        )
        trust = response.trust()
        if not self.policy.trust_ok(record.decision_level, trust,
                                    identity_verified=identity_verified):
            raise Rejected(
                f"{record.decision_level} decision cannot be approved by trust={trust!r}; "
                "use the host-native channel or a verified identity")

        # Idempotency: an identical nonce/action is a no-op; a different response
        # after approval cannot flip the outcome.
        for prior in record.responses:
            if prior.get("nonce") == response.nonce:
                return {"status": "IDEMPOTENT", "record": record.to_dict(),
                        "response": prior}
        if record.status in APPROVED_STATUSES:
            raise Rejected("decision already approved; create a new request for a change")

        STATE.apply_response(record, response, actor="human")
        self.store.save(record, event="decision-answered")
        return {"status": record.status, "record": record.to_dict(),
                "response": response.to_dict(), "brief": brief(record)}

    # ------------------------------------------------------------- maintenance
    def expire_due(self) -> list[str]:
        expired = []
        now = datetime.datetime.now(datetime.timezone.utc)
        for record in self.store.find(change_id=self.change_id):
            if record.status not in {S.PENDING.value, S.PRESENTED.value}:
                continue
            expires = _parse_iso(record.expires_at)
            if expires and now > expires:
                STATE.transition(record, S.EXPIRED.value, reason="timeout",
                                 actor="broker")
                self.store.save(record, event="decision-expired")
                expired.append(record.decision_id)
        return expired

    def cancel(self, decision_id: str, reason: str) -> dict:
        record = self.store.load(decision_id)
        if record is None:
            raise Rejected(f"unknown decision {decision_id}")
        STATE.transition(record, S.CANCELLED.value, reason=reason, actor="controller")
        self.store.save(record, event="decision-cancelled")
        return record.to_dict()

    def invalidate(self, decision_id: str, reason: str) -> dict:
        record = self.store.load(decision_id)
        if record is None:
            raise Rejected(f"unknown decision {decision_id}")
        STATE.invalidate(record, reason=reason)
        self.store.save(record, event="decision-invalidated")
        return record.to_dict()

    def revise_answer(self, old_decision_id: str, spec: dict,
                      context: dict | None = None,
                      *, reason: str = "user revised answer") -> dict:
        """Invalidate the old decision and submit a superseding clarification.

        Downstream dispatch must use ``latest_effective_decisions`` so only the
        new record counts; the old record remains readable.
        """
        old = self.store.load(old_decision_id)
        if old is None:
            raise Rejected(f"unknown decision {old_decision_id}")
        STATE.invalidate(old, reason=reason)
        self.store.save(old, event="decision-invalidated")
        result = self.submit(spec, context=context)
        new_record = result.get("record") or {}
        new_id = new_record.get("decision_id") or result.get("decision_id")
        if new_id:
            new = self.store.load(new_id)
            if new is not None:
                new.supersedes = old_decision_id
                new.presentation = {
                    **(new.presentation or {}),
                    "revises": old_decision_id,
                    "revise_reason": reason,
                }
                self.store.save(new, event="decision-supersedes")
                old.superseded_by = new_id
                self.store.save(old, event="decision-superseded-link")
                result["record"] = new.to_dict()
                result["supersedes"] = old_decision_id
        result["invalidated"] = old_decision_id
        return result

    def consume(self, *, phase: str | None = None,
                task_id: str | None = None) -> list[str]:
        """Mark approved decisions as APPLIED once the gated task really ran."""
        done = []
        for record in self.store.find(change_id=self.change_id):
            if record.status != S.APPROVED.value:
                continue
            if phase is not None and str(record.phase) != str(phase):
                continue
            if task_id and record.task_id not in ("", task_id):
                continue
            try:
                STATE.mark_applied(record, reason="gate consumed the approval")
            except STATE.IllegalTransition:
                continue
            self.store.save(record, event="decision-applied")
            done.append(record.decision_id)
        return done

    def invalidate_stale(self, *, input_hash: str, gate_hash: str,
                         phase: str | None = None, task_id: str | None = None) -> list[str]:
        changed = []
        for record in self.store.find(change_id=self.change_id):
            if record.status not in APPROVED_STATUSES:
                continue
            if phase is not None and str(record.phase) != str(phase):
                continue
            if task_id and record.task_id not in ("", task_id):
                continue
            if record.input_hash and input_hash and record.input_hash != input_hash:
                STATE.invalidate(record, reason="input hash drift")
                self.store.save(record, event="decision-invalidated")
                changed.append(record.decision_id)
            elif record.gate_hash and gate_hash and record.gate_hash != gate_hash:
                STATE.invalidate(record, reason="gate hash drift")
                self.store.save(record, event="decision-invalidated")
                changed.append(record.decision_id)
        return changed

    def merge(self, parent_id: str, child_ids: list[str], *, reason: str = "merged") -> dict:
        parent = self.store.load(parent_id)
        if parent is None:
            raise Rejected(f"unknown parent decision {parent_id}")
        for child_id in child_ids:
            if child_id == parent_id:
                continue
            child = self.store.load(child_id)
            if child is None:
                continue
            child.merged_into = parent_id
            child.presentation = {**child.presentation, "merged_reason": reason}
            self.store.save(child, event="decision-merged")
            if child_id not in parent.merges:
                parent.merges.append(child_id)
        self.store.save(parent, event="decision-merge-parent")
        return parent.to_dict()

    # ---------------------------------------------------------------- queries
    def pending(self, *, phase: str | None = None, task_id: str | None = None,
                text: bool = False) -> list[DecisionRequest]:
        text = bool(text)
        out = []
        for record in self.store.find(change_id=self.change_id):
            if record.status not in {S.PENDING.value, S.PRESENTED.value,
                                     S.COMMENTED.value, S.RESEARCH_REQUESTED.value}:
                continue
            if phase is not None and str(record.phase) != str(phase):
                continue
            if task_id is not None and record.task_id not in ("", task_id):
                continue
            out.append(record)
        return out

    def approved_for(self, *, phase: str | None = None,
                     task_id: str | None = None) -> list[DecisionRequest]:
        out = []
        for record in self.store.find(change_id=self.change_id):
            if record.status not in APPROVED_STATUSES:
                continue
            if phase is not None and str(record.phase) != str(phase):
                continue
            if task_id is not None and record.task_id not in ("", task_id):
                continue
            out.append(record)
        return out


def _expiry(level: str, override, policy: DecisionPolicy) -> str:
    seconds = int(override) if override else policy.timeout_for(level)
    at = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(seconds=seconds)
    return at.strftime("%Y-%m-%dT%H:%M:%SZ")


def brief(record: DecisionRequest) -> dict:
    """The three-part blocked brief required by the pipeline."""
    recommended = record.recommended()
    return {
        "decision_id": record.decision_id,
        "what_is_missing": (
            f"{record.decision_type}（{record.decision_level}）需要人类决策：{record.title}"
        ),
        "why_it_blocks_acceptance": record.why_human or (
            "该决策会改变验收范围、风险承担或不可逆后果，专家不能代替用户决定。"
        ),
        "what_human_must_do": (
            f"通过 {record.adapter or record.host} 交互选择"
            + (f"（推荐 {recommended.option_id}）" if recommended else "")
            + f"，或运行 decision_ctl.py respond --decision {record.decision_id}"
        ),
        "options": [o.to_dict() for o in record.options],
        "affected_tasks": record.affected_tasks,
        "created_at": record.created_at,
        "expires_at": record.expires_at,
    }
