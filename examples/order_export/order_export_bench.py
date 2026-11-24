"""100k 参考实现基准：样本数、延迟分布、P95 与环境戳。

只测量 examples/order_export 的纯内存实现，不代表服务端/BFF P95。
"""

from __future__ import annotations

import math
import platform
import time

from order_export import export_csv


def make_rows(n: int, tenant: str = "T-A") -> list[dict]:
    return [
        {
            "order_id": f"O{i:07d}",
            "tenant_id": tenant,
            "status": "paid",
            "total": i % 1000,
            "created_at": "2026-01-01T00:00:00",
            "customer_name": f"customer-{i}",
        }
        for i in range(n)
    ]


def _pct(sorted_values: list[float], q: float) -> float:
    if not sorted_values:
        return 0.0
    idx = max(0, math.ceil(q * len(sorted_values)) - 1)
    return sorted_values[min(idx, len(sorted_values) - 1)]


def run_bench(samples: int = 20, rows: int = 100_000, enforce_min_samples: bool = False) -> dict:
    if enforce_min_samples and samples < 20:
        raise ValueError("R9 requires at least 20 samples")
    data = make_rows(rows)
    params = {"tenant_id": "T-A"}

    # warmup（不计入样本）
    export_csv(data, params)

    durations = []
    csv_bytes = 0
    for _ in range(samples):
        started = time.perf_counter()
        body = export_csv(data, params)
        durations.append(time.perf_counter() - started)
        csv_bytes = len(body)

    ordered = sorted(durations)
    return {
        "rows": rows,
        "samples": samples,
        "csv_bytes": csv_bytes,
        "min_seconds": round(ordered[0], 6),
        "p50_seconds": round(_pct(ordered, 0.50), 6),
        "p95_seconds": round(_pct(ordered, 0.95), 6),
        "max_seconds": round(ordered[-1], 6),
        "durations_seconds": [round(d, 6) for d in durations],
        "env": {
            "python": platform.python_version(),
            "platform": platform.platform(),
            "machine": platform.machine(),
            "cpu_count": __import__("os").cpu_count(),
        },
        "scope": "examples/order_export 参考实现（内存）；不代表服务端/BFF P95",
    }
