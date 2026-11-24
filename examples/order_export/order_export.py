"""订单导出参考实现（Change E dogfood）。

只覆盖样例声明的四个能力面：筛选、字段投影、CSV 编码、容量/权限/审计。
不是生产代码；用于在同一个业务变更上真实跑通流水线门禁。
"""

from __future__ import annotations

import hashlib
import threading
import time

MAX_ROWS = 100_000
DEFAULT_DEADLINE_SECONDS = 30.0
PII_FIELDS = frozenset({"phone", "address"})
BASE_FIELDS = ("order_id", "status", "total", "created_at", "customer_name")
ALL_FIELDS = BASE_FIELDS + ("phone", "address")


class ExportError(Exception):
    def __init__(self, code: int, reason: str):
        super().__init__(f"{code} {reason}")
        self.code = code
        self.reason = reason


def normalize_filter(params: dict) -> dict:
    """把列表页 filter DSL 归一化为导出查询条件。"""
    tenant = (params.get("tenant_id") or "").strip()
    if not tenant:
        raise ExportError(400, "tenant_required")
    out = {"tenant_id": tenant}
    if params.get("status"):
        out["status"] = str(params["status"]).strip()
    for key in ("min_total", "max_total"):
        if params.get(key) is not None and str(params[key]).strip() != "":
            try:
                out[key] = float(params[key])
            except (TypeError, ValueError) as exc:
                raise ExportError(400, "invalid_number") from exc
    return out


def filter_hash(flt: dict) -> str:
    raw = "|".join(f"{k}={flt[k]}" for k in sorted(flt))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:12]


def select_orders(orders, flt: dict):
    out = []
    for row in orders:
        if row.get("tenant_id") != flt["tenant_id"]:
            continue
        if "status" in flt and row.get("status") != flt["status"]:
            continue
        total = row.get("total")
        if "min_total" in flt and (total is None or total < flt["min_total"]):
            continue
        if "max_total" in flt and (total is None or total > flt["max_total"]):
            continue
        out.append(row)
    return out


def project_fields(rows, fields, can_view_pii: bool):
    fields = tuple(fields)
    unknown = [f for f in fields if f not in ALL_FIELDS]
    if unknown:
        raise ExportError(400, "unknown_field")
    if not can_view_pii and PII_FIELDS.intersection(fields):
        raise ExportError(403, "pii_forbidden")
    return [{f: row.get(f) for f in fields} for row in rows]


def csv_cell(value) -> str:
    text = "" if value is None else str(value)
    if text[:1] in ("=", "+", "-", "@"):
        text = "'" + text
    if any(ch in text for ch in ',"\r\n'):
        text = '"' + text.replace('"', '""') + '"'
    return text


def export_csv(
    orders,
    params: dict,
    fields=BASE_FIELDS,
    *,
    can_view_pii: bool = False,
    deadline_seconds: float = DEFAULT_DEADLINE_SECONDS,
    max_rows: int = MAX_ROWS,
    clock=time.monotonic,
    audit_sink=None,
    actor: str = "system",
):
    started = clock()
    flt = {"tenant_id": (params.get("tenant_id") or "").strip()}
    try:
        flt = normalize_filter(params)
        rows = select_orders(orders, flt)
        if len(rows) > max_rows:
            raise ExportError(413, "too_many_rows")
        projected = project_fields(rows, fields, can_view_pii)
        lines = [",".join(csv_cell(f) for f in fields)]
        for idx, row in enumerate(projected, 1):
            lines.append(",".join(csv_cell(row.get(f)) for f in fields))
            if idx % 1000 == 0 and clock() - started > deadline_seconds:
                raise ExportError(408, "deadline_exceeded")
        if clock() - started > deadline_seconds:
            raise ExportError(408, "deadline_exceeded")
        body = "\r\n".join(lines) + "\r\n"
        if audit_sink is not None:
            audit_sink(audit_entry(flt["tenant_id"], actor, len(rows), filter_hash(flt), "success"))
        return b"\xef\xbb\xbf" + body.encode("utf-8")
    except ExportError as exc:
        if audit_sink is not None:
            audit_sink(audit_entry(
                flt.get("tenant_id", ""), actor, 0,
                filter_hash(flt) if flt.get("tenant_id") else "", f"aborted:{exc.reason}",
            ))
        raise


def apply_status_update(order: dict, event: dict) -> dict:
    """状态事件按版本单调应用；旧版本事件不得覆盖新状态。"""
    if int(event.get("version", 0)) <= int(order.get("version", 0)):
        return dict(order)
    updated = dict(order)
    updated["status"] = event["status"]
    updated["version"] = int(event["version"])
    return updated


class TenantSemaphore:
    def __init__(self, limit: int = 5):
        self.limit = limit
        self._inflight = {}
        self._lock = threading.Lock()

    def acquire(self, tenant_id: str) -> bool:
        with self._lock:
            current = self._inflight.get(tenant_id, 0)
            if current >= self.limit:
                return False
            self._inflight[tenant_id] = current + 1
            return True

    def release(self, tenant_id: str) -> None:
        with self._lock:
            current = self._inflight.get(tenant_id, 0)
            if current > 0:
                self._inflight[tenant_id] = current - 1

    def inflight(self, tenant_id: str) -> int:
        with self._lock:
            return self._inflight.get(tenant_id, 0)


def audit_entry(tenant_id: str, actor: str, row_count: int, flt_hash: str, status: str) -> dict:
    return {
        "tenant": tenant_id,
        "actor": actor,
        "row_count": row_count,
        "filter_hash": flt_hash,
        "status": status,
    }
