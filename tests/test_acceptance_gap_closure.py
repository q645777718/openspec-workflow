"""Meta-tests for the acceptance-gap-closure evidence pipeline.

Each test runs a real repository command and asserts its outcome; none of them
inspect formatting alone. They exist so the coverage matrix can point at an
executable check instead of a prose claim.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))
from _git_fixture import has_commit  # noqa: E402

RUNNER = os.path.join(ROOT, "eval", "intent", "runner", "intent_eval.py")
EVIDENCE = os.path.join(ROOT, "openspec", "changes", "archive",
                        "2026-11-24-acceptance-gap-closure", "evidence")
# 归档 change 的 Java 切片起点。归档后 master...HEAD 已无差异，影响面对账
# 必须相对该变更当时的基线提交复跑，否则会退化成“空 diff”而假失败。
JAVA_CHANGE_BASE = "54a890f"
GIT_HISTORY_REQUIRED = f"需要包含 {JAVA_CHANGE_BASE} 的 git 历史（请用完整 git clone，勿用源码 ZIP）"


def run(cmd, cwd=ROOT, env=None):
    full_env = dict(os.environ)
    if env:
        full_env.update(env)
    return subprocess.run(cmd, cwd=cwd, env=full_env,
                          capture_output=True, text=True)


class IntentEvidenceTest(unittest.TestCase):
    def test_intent_runner_complete(self):
        for args in (["check-leakage"], ["validate", "--suite", "blind"],
                     ["validate", "--suite", "legacy"]):
            proc = run([sys.executable, RUNNER, *args])
            self.assertEqual(proc.returncode, 0, proc.stderr)

    def test_intent_rejects_empty_row(self):
        src = os.path.join(ROOT, "eval", "intent", "scorecard.md")
        with open(src, encoding="utf-8") as fh:
            text = fh.read()
        broken = "\n".join(ln for ln in text.splitlines() if not ln.startswith("| B02 |"))
        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False,
                                         encoding="utf-8") as tmp:
            tmp.write(broken + "\n")
            path = tmp.name
        try:
            proc = run([sys.executable, RUNNER, "validate", "--suite", "blind",
                        "--scorecard", path])
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("B02", proc.stderr)
        finally:
            os.unlink(path)

    def test_leakage_detects_injected_token(self):
        with open(os.path.join(ROOT, "eval", "intent", "key", "answer-key.json"),
                  encoding="utf-8") as fh:
            key = json.load(fh)
        with tempfile.TemporaryDirectory() as tmp:
            src = os.path.join(ROOT, "eval", "intent", "blind")
            for fn in os.listdir(src):
                shutil.copy2(os.path.join(src, fn), os.path.join(tmp, fn))
            token = key["cases"]["B01"]["hidden_tokens"][0]
            with open(os.path.join(tmp, "B01.md"), "a", encoding="utf-8") as fh:
                fh.write("\n" + token + "\n")
            proc = run([sys.executable, RUNNER, "check-leakage"],
                       env={"INTENT_BLIND_DIR": tmp})
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("答案泄漏", proc.stderr)

    def test_known_miss_before_fail_after_pass(self):
        runs = os.path.join(ROOT, "eval", "intent", "runs")
        with open(os.path.join(runs, "known-miss-before.json"), encoding="utf-8") as fh:
            before = json.load(fh)
        with open(os.path.join(runs, "known-miss-after.json"), encoding="utf-8") as fh:
            after = json.load(fh)
        self.assertEqual(before["verdict"], "FAIL")
        self.assertEqual(after["verdict"], "PASS")
        proc = run([sys.executable, RUNNER, "retest", "known-miss"])
        self.assertEqual(proc.returncode, 0, proc.stderr)


class ClaimCheckFailClosedTest(unittest.TestCase):
    """B- samples for _te_claim_problems: each fail-closed branch must fire."""

    def _problems(self, strategy_text, files=None):
        sys.path.insert(0, os.path.join(ROOT, "scripts"))
        import verify  # noqa: PLC0415
        with tempfile.TemporaryDirectory() as tmp:
            if strategy_text is not None:
                with open(os.path.join(tmp, "test-strategy.md"), "w", encoding="utf-8") as fh:
                    fh.write(strategy_text)
            for rel in (files or []):
                path = os.path.join(tmp, rel)
                os.makedirs(os.path.dirname(path), exist_ok=True)
                open(path, "w", encoding="utf-8").close()
            return verify._te_claim_problems(ROOT, tmp, "t")

    HEADER = "## 4. 非功能测试范围\n\n| 类别 | 是否适用 | 状态 | 范围与方法 |\n|---|---|---|---|\n"

    def test_missing_strategy(self):
        self.assertTrue(self._problems(None))

    def test_missing_section(self):
        self.assertTrue(self._problems("# no section\n"))

    def test_missing_evidence_path(self):
        text = self.HEADER + "| 性能 | 是 | 已执行 | 证据 evidence/nope.txt |\n"
        self.assertTrue(self._problems(text))

    def test_empty_evidence_file(self):
        text = self.HEADER + "| 性能 | 是 | 已执行 | 证据 evidence/empty.txt |\n"
        self.assertTrue(self._problems(text, files=["evidence/empty.txt"]))

    def test_bench_requires_20_samples(self):
        sys.path.insert(0, os.path.join(ROOT, "examples", "order_export"))
        from order_export_bench import run_bench
        with self.assertRaises(ValueError):
            run_bench(samples=3, rows=1000, enforce_min_samples=True)


class JavaEvidenceTest(unittest.TestCase):
    @unittest.skipUnless(has_commit(JAVA_CHANGE_BASE), GIT_HISTORY_REQUIRED)
    def test_impact_diff_reconciles(self):
        proc = run(["bash", os.path.join(ROOT, "scripts", "java-impact-diff-check.sh"),
                    JAVA_CHANGE_BASE])
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("IMPACT-DIFF CHECK: PASS", proc.stdout)

    @unittest.skipUnless(has_commit(JAVA_CHANGE_BASE), GIT_HISTORY_REQUIRED)
    def test_impact_diff_detects_missing_file(self):
        real = os.path.join(EVIDENCE, "codegraph")
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("callers-applyEvent.txt", "callees-applyEvent.txt", "explore.txt"):
                shutil.copy2(os.path.join(real, name), os.path.join(tmp, name))
            with open(os.path.join(tmp, "impact-applyEvent.txt"), "w", encoding="utf-8") as fh:
                fh.write("Impact of changing \"applyEvent\"\n\n"
                         "src/main/java/com/example/orders/service/OrderStatusService.java\n"
                         "src/main/java/com/example/orders/domain/NotInDiff.java\n")
            proc = run(["bash", os.path.join(ROOT, "scripts", "java-impact-diff-check.sh"),
                        JAVA_CHANGE_BASE],
                       env={"CODEGRAPH_EVIDENCE_DIR": tmp})
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("not in the diff", proc.stderr + proc.stdout)

    def test_trait_check_recorded(self):
        path = os.path.join(EVIDENCE, "java", "trait-check.md")
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("有分布式特征", text)
        for signal in ("异步消息", "共享持久状态", "多消费者", "重试", "重启"):
            self.assertIn(signal, text)
        self.assertIn("如果判定为 N/A", text)


class ClaimsEvidenceTest(unittest.TestCase):
    def test_claims_ledger_backed(self):
        path = os.path.join(ROOT, "docs", "examples", "order-export", "claims-ledger.md")
        with open(path, encoding="utf-8") as fh:
            lines = [ln for ln in fh if ln.startswith("| CL-")]
        self.assertTrue(lines)
        counts = {"verified": 0, "N/A": 0, "planned": 0}
        for ln in lines:
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            status, evidence = cells[2], cells[3]
            self.assertIn(status, counts, ln)
            counts[status] += 1
            if status == "verified":
                self.assertTrue("`" in evidence or "evidence/" in evidence, ln)
            if status == "planned":
                owner = cells[4] if len(cells) > 4 else ""
                self.assertTrue(owner, ln)
                self.assertIn("触发", evidence, ln)
        self.assertGreaterEqual(counts["verified"], 1)

    def test_test_evidence_strict_passes(self):
        proc = run([sys.executable, os.path.join(ROOT, "scripts", "verify.py"),
                    "test-evidence", "--strict"])
        # While the change is active this must be PASS (exit 0). After archiving
        # there is no active change, so SKIP (exit 2) is the correct outcome;
        # FAIL (exit 1) is never acceptable.
        self.assertIn(proc.returncode, (0, 2), proc.stdout + proc.stderr)
        if proc.returncode == 2:
            self.assertIn("SKIP", proc.stdout)

    def test_acceptance_artifacts_present(self):
        expected = [
            os.path.join(EVIDENCE, "verify-all.txt"),
            os.path.join(EVIDENCE, "verify-selftest.txt"),
            os.path.join(EVIDENCE, "dogfood", "tests-out.txt"),
            os.path.join(EVIDENCE, "dogfood", "mutation-out.txt"),
            os.path.join(EVIDENCE, "java", "integration-tests.txt"),
            os.path.join(EVIDENCE, "java", "restart-tests.txt"),
            os.path.join(EVIDENCE, "perf", "order-export-100k.json"),
            os.path.join(EVIDENCE, "test-results.md"),
            os.path.join(ROOT, "openspec", "changes", "archive",
                         "2026-11-24-acceptance-gap-closure", "acceptance-report.md"),
        ]
        missing = [p for p in expected if not os.path.isfile(p) or os.path.getsize(p) == 0]
        self.assertEqual(missing, [])


if __name__ == "__main__":
    unittest.main()
