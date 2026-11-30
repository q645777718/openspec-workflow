#!/usr/bin/env python3
"""RA15 dogfood: a real interview -> signed baseline -> design -> dev -> test chain.

This is a *new* chain (not a replay of the CB14 E2E). It drives the real CLIs
against a throwaway project, runs the project's own unit tests before and after
the change, refreshes project knowledge afterwards, and writes reproducible
evidence (commands + exit codes + outputs).

Honesty note: the baseline decision is produced by the decision broker with a
``terminal`` trust response issued by this harness, not by a human popup. The
evidence records that explicitly. A real host-native approval is RA09's
evidence; RA15 covers the chain mechanics and artifacts.

Usage:
    python3 scripts/e2e/ra_full_chain.py --workdir /tmp/ra15 [--json]
"""
from __future__ import annotations

import argparse
import json
import os
import secrets
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

from wf import requirements as R  # noqa: E402
from wf.decision import DecisionBroker, DecisionPolicy, DecisionStore  # noqa: E402
from wf.decision.adapters.terminal import TerminalAdapter  # noqa: E402

CHANGE_NAME = "ra-e2e-demo"


class Chain:
    def __init__(self, workdir: Path):
        self.workdir = workdir
        self.target = workdir / "project"
        self.change = workdir / "openspec" / "changes" / CHANGE_NAME
        self.keyfile = workdir / "keys" / "ra-hmac.key"
        self.steps: list[dict] = []

    # ---------------------------------------------------------------- helpers
    def _env(self, base=None) -> dict:
        env = dict(os.environ if base is None else base)
        env["OPENSPEC_REQUIREMENT_HMAC_KEY_FILE"] = str(self.keyfile)
        env["PYTHONPATH"] = str(SCRIPTS)
        return env

    def run(self, name: str, cmd: list[str], *, cwd: Path | None = None,
            expect=(0,), timeout: int = 120) -> subprocess.CompletedProcess:
        started = time.time()
        proc = subprocess.run([str(c) for c in cmd], cwd=str(cwd or self.workdir),
                              capture_output=True, text=True, timeout=timeout,
                              env=self._env())
        step = {"step": name, "command": [str(c) for c in cmd],
                "cwd": str(cwd or self.workdir), "exit": proc.returncode,
                "stdout": proc.stdout[-8000:], "stderr": proc.stderr[-4000:],
                "seconds": round(time.time() - started, 3)}
        self.steps.append(step)
        if proc.returncode not in expect:
            raise SystemExit(
                f"step {name!r} failed: exit={proc.returncode} (expected {expect})\n"
                f"stdout:\n{proc.stdout[-2000:]}\nstderr:\n{proc.stderr[-2000:]}")
        return proc

    def req(self, *args, expect=(0,)) -> dict:
        proc = self.run("req_ctl " + " ".join(args[:2]), [sys.executable, SCRIPTS / "req_ctl.py", *args], expect=expect)
        try:
            return json.loads(proc.stdout)
        except json.JSONDecodeError:
            return {"raw": proc.stdout}

    # ---------------------------------------------------------------- project
    def make_project(self) -> None:
        (self.target / "src").mkdir(parents=True, exist_ok=True)
        (self.target / "tests").mkdir(parents=True, exist_ok=True)
        (self.target / "pyproject.toml").write_text(
            "[project]\nname = \"slug-demo\"\nversion = \"0.1.0\"\n", encoding="utf-8")
        (self.target / "CONTEXT.md").write_text(
            "# Slug Demo\n\nURL slug helper used by the export feature.\n", encoding="utf-8")
        self.buggy = (
            'def slugify(text: str) -> str:\n'
            '    """Turn a title into a URL slug."""\n'
            '    return text.lower().replace(" ", "-")\n'
        )
        (self.target / "src" / "slug.py").write_text(self.buggy, encoding="utf-8")
        (self.target / "tests" / "test_slug.py").write_text(
            'import sys\n'
            'import unittest\n'
            'from pathlib import Path\n'
            '\n'
            'sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))\n'
            'from slug import slugify\n'
            '\n'
            '\n'
            'class SlugTest(unittest.TestCase):\n'
            '    def test_punctuation(self):\n'
            '        self.assertEqual(slugify("Hello, World!"), "hello-world")\n'
            '\n'
            '    def test_collapse_spaces(self):\n'
            '        self.assertEqual(slugify("  A  B "), "a-b")\n'
            '\n'
            '    def test_unicode_folds_to_ascii(self):\n'
            '        self.assertEqual(slugify("Crème Brûlée"), "creme-brulee")\n'
            '\n'
            '\n'
            'if __name__ == "__main__":\n'
            '    unittest.main()\n', encoding="utf-8")

    def fix_project(self) -> None:
        (self.target / "src" / "slug.py").write_text(
            'import re\n'
            'import unicodedata\n'
            '\n'
            '\n'
            'def slugify(text: str) -> str:\n'
            '    """Fold to ASCII, then collapse every separator to one hyphen."""\n'
            '    folded = unicodedata.normalize("NFKD", text)\n'
            '    folded = folded.encode("ascii", "ignore").decode("ascii")\n'
            '    return re.sub(r"[^a-z0-9]+", "-", folded.lower()).strip("-")\n',
            encoding="utf-8")

    # ----------------------------------------------------------------- chain
    def create_change(self) -> None:
        self.change.mkdir(parents=True, exist_ok=True)
        (self.change / ".openspec.yaml").write_text(
            f"name: {CHANGE_NAME}\nstatus: aligned\nrequirement_hardening: true\n",
            encoding="utf-8")
        self.req("init", "--change-dir", self.change, "--json")

    def interview(self) -> None:
        ctx = self.req("context", "--change-dir", self.change,
                       "--target", self.target, "--json")
        assert ctx.get("status") == "OK", ctx
        a = self.req("ask", "--change-dir", self.change, "--class", "A",
                     "--text", "Which slug rules do the existing tests assert?",
                     "--evidence", "project/tests/test_slug.py", "--json")
        self.req("answer", "--change-dir", self.change, "--id", a["question"]["id"],
                 "--answer", "punctuation collapses, spaces collapse, unicode folds",
                 "--source", "user_answer", "--json")
        c = self.req("ask", "--change-dir", self.change, "--class", "C",
                     "--text", "Should non-ASCII text be transliterated or dropped?",
                     "--json")
        self.req("answer", "--change-dir", self.change, "--id", c["question"]["id"],
                 "--answer", "fold to ASCII, drop what cannot fold", "--json")
        self.req("ask", "--change-dir", self.change, "--class", "B",
                 "--text", "Which implementation technique?",
                 "--answer", "stdlib unicodedata.normalize + regex", "--source",
                 "user_decision", "--json")
        self.req("require", "--change-dir", self.change, "--kind", "goal",
                 "--text", "Exported titles become URL-safe slugs", "--source",
                 "user_input", "--acceptance", "AS-1..AS-3", "--json")
        self.req("require", "--change-dir", self.change, "--kind", "constraint",
                 "--text", "No third-party dependency", "--source", "user_input", "--json")
        self.req("require", "--change-dir", self.change, "--kind", "solution",
                 "--text", "Normalize with unicodedata + regex", "--source",
                 "user_decision", "--json")
        self.req("require", "--change-dir", self.change, "--kind", "fact",
                 "--text", "Existing tests define the desired slug shape",
                 "--source", "config_test_fact", "--evidence",
                 "project/tests/test_slug.py", "--json")

    def adversarial(self) -> dict:
        review = self.req("review", "--change-dir", self.change,
                          "--role", "testing-acceptance-adversary",
                          "--independent", "--scope", "requirement baseline",
                          "--evidence", "evidence/ra08-independent-review.json",
                          "--json")
        rid = review["review"]["id"]
        findings = [
            {"id": "F1", "text": "unicode transliteration boundary is undefined",
             "severity": "high", "blocking": False, "role": "testing-acceptance-adversary",
             "independent": True, "review_id": rid,
             "resolution": "acceptance sample AS-3 added", "status": "closed"},
            {"id": "F2", "text": "empty string behaviour was not specified",
             "severity": "medium", "blocking": False,
             "role": "testing-acceptance-adversary", "independent": True,
             "review_id": rid, "resolution": "documented as empty output", "status": "closed"},
            {"id": "F3", "text": "repeated separators were not covered",
             "severity": "medium", "blocking": False,
             "role": "testing-acceptance-adversary", "independent": True,
             "review_id": rid, "resolution": "AS-2 covers repeated spaces", "status": "closed"},
            {"id": "F4", "text": "leading/trailing separators are not specified",
             "severity": "critical", "blocking": True,
             "role": "testing-acceptance-adversary", "independent": True,
             "review_id": rid},
        ]
        path = self.workdir / "findings.json"
        path.write_text(json.dumps(findings, ensure_ascii=False, indent=2) + "\n",
                        encoding="utf-8")
        result = self.req("findings-import", "--change-dir", self.change,
                          "--file", path, "--json")
        assert len(result.get("imported", [])) == 4, result
        return result["summary"]

    def confirm(self) -> tuple[str, str]:
        data = R.load(self.change)
        prospective = R.compute_hash(data)
        adapter = TerminalAdapter()
        store = DecisionStore(self.change / ".decisions")
        broker = DecisionBroker(store, DecisionPolicy(), adapter,
                                run_id="ra-e2e-run", change_id=CHANGE_NAME,
                                host=adapter.host_id)
        submitted = broker.submit({
            "decision_type": "requirement_scope",
            "phase": "0",
            "question": "Approve the RA15 dogfood requirement baseline?",
            "title": "RA15 baseline approval",
            "input_hash": prospective,
            "gate_hash": "ra-e2e-gate-1",
            "expert_role": "product-manager",
        })
        decision_id = submitted["decision_id"]
        record = store.load(decision_id)
        challenge = (record.presentation or {}).get("challenge")
        broker.respond(decision_id, action="accept", responder="ra-e2e-harness",
                       source="terminal", challenge=challenge,
                       reason="harness decision for RA15 chain evidence",
                       attestation={"trust": "terminal", "adapter": adapter.host_id,
                                    "channel": "terminal", "capability": "H1",
                                    "degraded": False})
        self.confirm_record = {
            "decision_id": decision_id,
            "prospective_hash": prospective,
            "status": store.load(decision_id).status,
            "trust": "terminal",
            "responder": "ra-e2e-harness",
            "note": "harness-issued terminal response; not a human popup (RA09 covers host-native)",
        }
        return decision_id, prospective

    def blocking_negative(self) -> None:
        """An open blocking finding must reject the baseline before confirmation."""
        blocked = self.req("baseline", "--change-dir", self.change,
                           "--decision", "dec-pending", "--confirmed-by", "ra-e2e-harness",
                           "--require-independent", "--json", expect=(1,))
        assert blocked.get("status") == "REJECTED", blocked
        assert "blocking" in (blocked.get("error") or ""), blocked
        self.req("close", "--change-dir", self.change, "--id", "F4",
                 "--resolution", "strip leading/trailing separators",
                 "--closed-by", "testing-acceptance-adversary", "--json")

    def baseline(self, decision_id: str, findings: dict) -> None:
        result = self.req("baseline", "--change-dir", self.change,
                          "--decision", decision_id, "--confirmed-by", "ra-e2e-harness",
                          "--require-independent", "--json")
        assert result["signature"] == "valid", result
        assert result["findings"]["total"] >= 4, result
        assert result["findings"]["blocking_open"] == 0, result
        status = self.req("status", "--change-dir", self.change,
                          "--require-signature", "--require-independent", "--json")
        assert status["problems"] == [], status

    def design_and_dev(self) -> None:
        (self.change / "design.md").write_text(
            "# Design: RA15 slug chain\n\n"
            "## Decision\n\n"
            "Use `unicodedata.normalize('NFKD')` + ASCII encode + `re.sub` (stdlib only).\n\n"
            "## Alternatives\n\n"
            "- third-party `python-slugify`: rejected (constraint: no dependency)\n"
            "- manual char map: rejected (incomplete, high maintenance)\n\n"
            "## Reuse\n\n"
            "`src/slug.py` is the single existing entry point; extend it, do not add a layer.\n",
            encoding="utf-8")
        (self.change / "tasks.md").write_text(
            "# Tasks\n\n| id | task | status | test |\n|---|---|---|---|\n"
            "| T01 | implement ASCII folding + separator collapse | done | "
            "`python3 -m unittest discover -s tests` |\n", encoding="utf-8")
        spec = self.change / "specs" / CHANGE_NAME
        spec.mkdir(parents=True, exist_ok=True)
        (spec / "spec.md").write_text(
            "# Slug contract\n\n## Requirement\n\nTitles are folded to ASCII and reduced "
            "to lowercase hyphen-separated slugs.\n\n## Validation Matrix\n\n"
            "| id | check | phase |\n|---|---|---|\n"
            "| V1 | punctuation collapses | 3 |\n| V2 | repeated spaces collapse | 3 |\n"
            "| V3 | unicode folds or drops | 3 |\n", encoding="utf-8")
        evidence = self.change / "evidence"
        evidence.mkdir(exist_ok=True)
        (evidence / "acceptance.md").write_text(
            "# Acceptance samples\n\n- AS-1 `Hello, World!` -> `hello-world`\n"
            "- AS-2 `  A  B ` -> `a-b`\n- AS-3 `Crème Brûlée` -> `creme-brulee`\n",
            encoding="utf-8")

    def red_green(self) -> None:
        red = self.run("target tests (red)", [sys.executable, "-m", "unittest",
                                              "discover", "-s", "tests", "-v"],
                       cwd=self.target, expect=(1,))
        self.fix_project()
        green = self.run("target tests (green)", [sys.executable, "-m", "unittest",
                                                   "discover", "-s", "tests", "-v"],
                         cwd=self.target, expect=(0,))
        assert "FAILED" in red.stderr or "FAILED" in red.stdout
        assert "OK" in green.stderr or "OK" in green.stdout

    def knowledge_update(self) -> None:
        before = R.load(self.change)["project_context"]["fingerprint"]
        with open(self.target / "CONTEXT.md", "a", encoding="utf-8") as fh:
            fh.write("\n## Knowledge update (RA15 chain)\n\n"
                     "Slug contract verified by `tests/test_slug.py` (3 passing).\n")
        after = self.req("context", "--change-dir", self.change,
                         "--target", self.target, "--json")
        assert after.get("status") == "OK", after
        after_fp = after["context"]["fingerprint"]
        assert after_fp != before, "knowledge refresh did not observe the CONTEXT.md write"
        self.knowledge = {"fingerprint_before": before,
                          "fingerprint_after": after_fp,
                          "context_md_updated": True}

    def gate_and_tamper(self) -> None:
        import flow_gate as FG
        os.environ["OPENSPEC_REQUIREMENT_HMAC_KEY_FILE"] = str(self.keyfile)
        try:
            res = FG.build_res("ra15")
            FG._requirement_gate(str(self.change), "1", res)
        finally:
            os.environ.pop("OPENSPEC_REQUIREMENT_HMAC_KEY_FILE", None)
        self.gate = {"status": res.status, "lines": list(res.lines)}
        assert res.status == "PASS", res.lines
        # RA14 negative: recompute the plain hash after editing a requirement.
        data = R.load(self.change)
        data["requirements"].append({"id": "REQ-X", "statement": "forged scope",
                                     "source": "user_input", "kind": "goal",
                                     "status": "open"})
        data["baseline"]["hash"] = R.compute_hash(data)
        problems = R.verify(data, hmac_key=self.keyfile.read_bytes(),
                            require_signature=True)
        self.tamper = {"problems": problems,
                       "caught": any("signature does not match" in p for p in problems)}
        assert self.tamper["caught"], problems

    def run_all(self) -> dict:
        if self.workdir.exists():
            shutil.rmtree(self.workdir)
        self.workdir.mkdir(parents=True)
        self.keyfile.parent.mkdir(parents=True, exist_ok=True)
        self.keyfile.write_bytes(secrets.token_bytes(32))
        self.keyfile.chmod(0o600)
        self.make_project()
        self.create_change()
        self.interview()
        findings = self.adversarial()
        self.blocking_negative()
        decision_id, prospective = self.confirm()
        self.baseline(decision_id, findings)
        findings = R.findings_summary(R.load(self.change))
        self.design_and_dev()
        self.red_green()
        self.knowledge_update()
        self.gate_and_tamper()
        return {
            "version": 1,
            "change": CHANGE_NAME,
            "workdir": str(self.workdir),
            "decision": self.confirm_record,
            "findings": findings,
            "knowledge": self.knowledge,
            "gate": self.gate,
            "tamper": self.tamper,
            "steps": self.steps,
        }


def render_markdown(result: dict) -> str:
    lines = ["# RA15 新链路：访谈 → 签名基线 → 设计 → 开发 → 测试 → 知识更新", "",
             f"- change: `{result['change']}`", f"- workdir: `{result['workdir']}`",
             f"- decision: `{result['decision']['decision_id']}` "
             f"(trust={result['decision']['trust']}, responder={result['decision']['responder']})",
             f"- findings: {result['findings']['total']} (independent "
             f"{result['findings']['independent']}, reviews {result['findings']['reviews']}), "
             f"digest `{result['findings']['digest']}`",
             f"- requirement gate: **{result['gate']['status']}**",
             f"- tamper after plain-hash recompute: "
             f"**{'caught' if result['tamper']['caught'] else 'MISSED'}**",
             "", "## 实际命令与输出", "",
             "| step | command | exit |", "|---|---|---|"]
    for step in result["steps"]:
        cmd = " ".join(step["command"])
        lines.append(f"| {step['step']} | `{cmd}` | {step['exit']} |")
    lines += ["", "## 关键输出", ""]
    for name in ("target tests (red)", "target tests (green)"):
        step = next(s for s in result["steps"] if s["step"] == name)
        tail = (step["stderr"] or step["stdout"]).strip().splitlines()[-4:]
        lines += [f"### {name} (exit {step['exit']})", "", "```", *tail, "```", ""]
    lines += ["## 诚实声明", "",
              "- 基线决策由决策 broker 以 `terminal` trust 由本 harness 签发，"
              "**不是人类弹窗**；真实宿主原生批准的证据仍是 RA09。",
              "- 签名密钥是本次运行生成的临时测试密钥（workdir 内、0600），"
              "用于验证 HMAC 闭环；生产密钥须由用户放在仓库之外并通过 "
              "`OPENSPEC_REQUIREMENT_HMAC_KEY_FILE` 提供。", ""]
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--workdir", default="/tmp/ra15-e2e")
    ap.add_argument("--evidence-dir")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    chain = Chain(Path(args.workdir).expanduser().resolve())
    result = chain.run_all()
    out = Path(args.evidence_dir).expanduser().resolve() if args.evidence_dir else chain.workdir
    out.mkdir(parents=True, exist_ok=True)
    (out / "ra15-run.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out / "ra15-full-chain.md").write_text(render_markdown(result), encoding="utf-8")
    if args.json:
        print(json.dumps({"status": "PASS", "evidence": str(out),
                          "gate": result["gate"]["status"],
                          "tamper_caught": result["tamper"]["caught"]},
                         ensure_ascii=False, indent=2))
    else:
        print(f"PASS: RA15 chain complete; evidence written to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
