import unittest

import order_export as oe


def order(**over):
    row = {
        "tenant_id": "T-A",
        "order_id": "O-1",
        "status": "paid",
        "total": 100.0,
        "created_at": "2026-11-01T10:00:00Z",
        "customer_name": "Alice",
        "phone": "13800000000",
        "address": "Shanghai",
    }
    row.update(over)
    return row


class FakeClock:
    def __init__(self, *values):
        self.values = list(values)

    def __call__(self):
        return self.values.pop(0) if len(self.values) > 1 else self.values[0]


class OrderExportTests(unittest.TestCase):
    def test_filter_and_tenant_isolation(self):
        rows = [
            order(order_id="A1", status="paid"),
            order(order_id="A2", status="pending"),
            order(order_id="B1", tenant_id="T-B", status="paid"),
        ]
        out = oe.select_orders(rows, oe.normalize_filter({"tenant_id": "T-A", "status": "paid"}))
        self.assertEqual([r["order_id"] for r in out], ["A1"])

    def test_total_range_filter(self):
        rows = [order(order_id="L", total=10), order(order_id="M", total=50), order(order_id="H", total=90)]
        out = oe.select_orders(rows, oe.normalize_filter({"tenant_id": "T-A", "min_total": "20", "max_total": "80"}))
        self.assertEqual([r["order_id"] for r in out], ["M"])

    def test_empty_status_exports_all_tenant_rows(self):
        rows = [order(order_id="A1", status="paid"), order(order_id="A2", status="pending")]
        out = oe.select_orders(rows, oe.normalize_filter({"tenant_id": "T-A"}))
        self.assertEqual(len(out), 2)

    def test_invalid_number_400(self):
        with self.assertRaises(oe.ExportError) as ctx:
            oe.normalize_filter({"tenant_id": "T-A", "min_total": "abc"})
        self.assertEqual(ctx.exception.code, 400)

    def test_capacity_boundary_100k_exact(self):
        rows = [order(order_id=f"O-{i}") for i in range(oe.MAX_ROWS)]
        data = oe.export_csv(rows, {"tenant_id": "T-A"})
        self.assertTrue(data.startswith(b"\xef\xbb\xbf"))

    def test_csv_bom_and_fixed_columns(self):
        data = oe.export_csv([order()], {"tenant_id": "T-A"})
        self.assertTrue(data.startswith(b"\xef\xbb\xbf"))
        header = data[3:].decode("utf-8").split("\r\n")[0]
        self.assertEqual(header, "order_id,status,total,created_at,customer_name")

    def test_pii_requires_permission(self):
        with self.assertRaises(oe.ExportError) as ctx:
            oe.export_csv([order()], {"tenant_id": "T-A"}, ("order_id", "phone"))
        self.assertEqual(ctx.exception.code, 403)
        data = oe.export_csv(
            [order()], {"tenant_id": "T-A"}, ("order_id", "phone"), can_view_pii=True
        )
        self.assertIn(b"13800000000", data)

    def test_row_cap_413(self):
        rows = [order(order_id=f"O-{i}") for i in range(oe.MAX_ROWS + 1)]
        with self.assertRaises(oe.ExportError) as ctx:
            oe.export_csv(rows, {"tenant_id": "T-A"})
        self.assertEqual(ctx.exception.code, 413)

    def test_formula_injection_escaped(self):
        data = oe.export_csv(
            [order(customer_name="=SUM(A1:A2)")], {"tenant_id": "T-A"}, ("order_id", "customer_name")
        )
        self.assertIn(b"'=SUM(A1:A2)", data)

    def test_formula_injection_plus_minus_at(self):
        for value in ("+1", "-1", "@cmd"):
            data = oe.export_csv(
                [order(customer_name=value)], {"tenant_id": "T-A"}, ("order_id", "customer_name")
            )
            self.assertIn(("'" + value).encode("utf-8"), data)

    def test_unknown_field_400(self):
        with self.assertRaises(oe.ExportError) as ctx:
            oe.export_csv([order()], {"tenant_id": "T-A"}, ("order_id", "secret"))
        self.assertEqual(ctx.exception.code, 400)

    def test_deadline_exceeded_408(self):
        with self.assertRaises(oe.ExportError) as ctx:
            oe.export_csv([order()], {"tenant_id": "T-A"}, clock=FakeClock(0, 31))
        self.assertEqual(ctx.exception.code, 408)

    def test_stale_status_does_not_overwrite_new(self):
        current = order(status="paid", version=2)
        stale = {"status": "pending", "version": 1}
        self.assertEqual(oe.apply_status_update(current, stale)["status"], "paid")

    def test_newer_status_wins(self):
        current = order(status="paid", version=2)
        newer = {"status": "shipped", "version": 3}
        self.assertEqual(oe.apply_status_update(current, newer)["status"], "shipped")

    def test_semaphore_limit_and_release(self):
        sem = oe.TenantSemaphore(limit=5)
        for _ in range(5):
            self.assertTrue(sem.acquire("T-A"))
        self.assertFalse(sem.acquire("T-A"))
        sem.release("T-A")
        self.assertTrue(sem.acquire("T-A"))
        self.assertEqual(sem.inflight("T-A"), 5)

    def test_audit_entry_has_no_pii_body(self):
        entry = oe.audit_entry("T-A", "u-1", 3, oe.filter_hash({"tenant_id": "T-A"}), "success")
        self.assertEqual(entry["row_count"], 3)
        self.assertTrue(entry["filter_hash"])
        self.assertNotIn("13800000000", str(entry))

    def test_export_writes_success_audit(self):
        sink = []
        oe.export_csv([order()], {"tenant_id": "T-A"}, audit_sink=sink.append)
        self.assertEqual(sink[0]["status"], "success")
        self.assertEqual(sink[0]["row_count"], 1)

    def test_export_writes_rejection_audit(self):
        sink = []
        with self.assertRaises(oe.ExportError):
            oe.export_csv(
                [order()], {"tenant_id": "T-A"}, ("order_id", "phone"), audit_sink=sink.append
            )
        self.assertTrue(sink[0]["status"].startswith("aborted"))
        self.assertNotIn("13800000000", str(sink[0]))

    def test_export_writes_400_audit(self):
        sink = []
        with self.assertRaises(oe.ExportError):
            oe.export_csv(
                [order()], {"tenant_id": "T-A", "min_total": "abc"}, audit_sink=sink.append
            )
        self.assertEqual(sink[0]["status"], "aborted:invalid_number")


if __name__ == "__main__":
    unittest.main()


class TestPerformanceBaseline(unittest.TestCase):
    """REQ-7 / OE-R9-1: 参考实现 100k P95 <= 30s（20 样本，非服务端 SLA）。"""

    def test_perf_100k_p95_under_30s(self):
        from order_export_bench import run_bench
        result = run_bench(samples=20, rows=100_000)
        self.assertEqual(result["rows"], 100_000)
        self.assertEqual(result["samples"], 20)
        self.assertGreater(result["csv_bytes"], 0)
        self.assertLessEqual(result["p95_seconds"], 30.0)
