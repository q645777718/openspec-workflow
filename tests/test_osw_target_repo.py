#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""目标仓作用域回归 —— 锁死「osw 检查你的项目，而不是工具仓」这一契约。

背景（2026-12-20 独立验收 #2 抓到的假绿）：
``osw check`` 曾把 ``REPO_ROOT``（工具仓）传给 ``run_checks``。于是接入方仓库里
放一个**必失败**的测试，``osw check`` 仍报 ``test rc=0`` —— 门禁形同虚设。
这些用例保证该缺陷不可回归：目标仓红必须判红，且各类产物落在目标仓内。
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import osw_state as S  # noqa: E402
import osw_verify as O  # noqa: E402
from gate_fixture import approve_phase  # noqa: E402


def run_osw(*args: str, cwd: Path | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPTS / "osw.py"), *args],
        cwd=str(cwd or ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


def make_repo(base: Path, *, passing: bool) -> Path:
    """最小目标仓：calc.py + tests/test_calc.py（可按需红/绿）。"""
    (base / "tests").mkdir(parents=True, exist_ok=True)
    (base / "calc.py").write_text("def add(a, b):\n    return a + b\n", encoding="utf-8")
    body = "    assert add(1, 2) == 3\n" if passing else "    assert add(1, 2) == 99\n"
    (base / "tests" / "test_calc.py").write_text(
        "from calc import add\n\n\ndef test_add():\n" + body, encoding="utf-8"
    )
    return base


def make_change(repo: Path, name: str, *, dod: bool = True) -> Path:
    change = repo / "openspec" / "changes" / name
    change.mkdir(parents=True, exist_ok=True)
    (change / ".openspec.yaml").write_text(
        f"name: {name}\nstatus: aligned\n", encoding="utf-8"
    )
    (change / "issue.md").write_text("# Issue\n\n## 现状\n\n- x\n", encoding="utf-8")
    plan = "# Plan\n\n## Definition of Done（每条必须可判定）\n\n| id | Given | When | Then | 验证命令 |\n" \
           "|----|-------|------|------|----------|\n"
    plan += "| D1 | 调 add | 传 1,2 | 返回 3 | `pytest -q` |\n" if dod else ""
    (change / "plan.md").write_text(plan, encoding="utf-8")
    (change / "design.md").write_text("# Design\n", encoding="utf-8")
    S.init(change, force=True)
    return change


class TargetRepoScopeTests(unittest.TestCase):
    """osw check/verify/learn 必须作用于 --repo / cwd 指向的仓。"""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="osw-target-"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_check_fails_on_target_repo_failing_test(self):
        """核心回归：目标仓有必失败测试 ⇒ check 必须 FAIL（旧实现假绿 rc=0）。"""
        repo = make_repo(self.tmp / "repo", passing=False)
        proc = run_osw("check", "--repo", str(repo), "--profile", "core")
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("test", proc.stdout)
        self.assertIn("FAIL = test", proc.stdout)

    def test_check_passes_on_target_repo_green_tests(self):
        repo = make_repo(self.tmp / "repo", passing=True)
        proc = run_osw("check", "--repo", str(repo), "--profile", "core")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn(f"repo={repo.resolve()}", proc.stdout)

    def test_check_runs_from_target_cwd_without_repo_flag(self):
        """缺省不是工具仓：cwd 在目标仓里就作用于目标仓。"""
        repo = make_repo(self.tmp / "repo", passing=False)
        make_change(repo, "demo")
        proc = run_osw("check", "--profile", "core", cwd=repo)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn(f"repo={repo.resolve()}", proc.stdout)

    def test_outside_any_repo_refuses_instead_of_checking_tool_repo(self):
        """不在任何 openspec 仓内时**报错**，不静默改检查工具仓（假绿 + 自我递归）。"""
        outside = self.tmp / "nowhere"
        outside.mkdir()
        proc = run_osw("check", "--profile", "core", cwd=outside)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("不在 openspec 仓内", proc.stderr)

    def test_specs_not_applicable_for_plain_repo(self):
        repo = make_repo(self.tmp / "repo", passing=True)
        self.assertNotIn("specs", O.available_checks(repo))
        self.assertNotIn("specs", O.filter_profile(repo, ["build", "specs", "deps"]))

    def test_specs_kept_for_instrumented_repo(self):
        """接了 verify.py 规则集的仓仍保留 specs（不能为了绿灯一律剔除）。"""
        repo = make_repo(self.tmp / "repo", passing=True)
        (repo / "scripts").mkdir()
        (repo / "scripts" / "invariants.json").write_text("{}", encoding="utf-8")
        (repo / "openspec").mkdir(exist_ok=True)
        (repo / "openspec" / "config.yaml").write_text("name: x\n", encoding="utf-8")
        self.assertIn("specs", O.available_checks(repo))

    def test_learn_writes_target_memory(self):
        repo = make_repo(self.tmp / "repo", passing=True)
        proc = run_osw("learn", "--repo", str(repo), "--note", "目标仓经验")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        memory = repo / ".osw" / "memory.md"
        self.assertTrue(memory.is_file())
        self.assertIn("目标仓经验", memory.read_text(encoding="utf-8"))
        self.assertFalse((ROOT / ".osw" / "memory.md").read_text(
            encoding="utf-8").count("目标仓经验"))


class BareNameAndRunTests(unittest.TestCase):
    """裸名与 osw run 的接线：旧实现只认绝对/相对路径，裸名会静默指向错误目录。"""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="osw-run-"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _git(self, repo: Path, *args: str) -> None:
        subprocess.run(["git", "-C", str(repo), *args], check=True,
                       capture_output=True, text=True)

    def test_state_advance_accepts_bare_name(self):
        repo = make_repo(self.tmp / "repo", passing=True)
        change = make_change(repo, "demo")
        approve_phase(change, "0")  # HITL 夹具：本用例验裸名解析，不验决策
        proc = run_osw("state", "advance", "--repo", str(repo), "--change", "demo",
                       "--phase", "S0")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(S.load(repo / "openspec" / "changes" / "demo")["current"], "S0")

    def test_next_accepts_bare_name(self):
        repo = make_repo(self.tmp / "repo", passing=True)
        make_change(repo, "demo")
        proc = run_osw("next", "--repo", str(repo), "--change", "demo", "--json")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn('"phase"', proc.stdout)

    def test_run_collect_green_advances_to_s4(self):
        repo = make_repo(self.tmp / "repo", passing=True)
        change = make_change(repo, "demo")
        self._git(repo, "init", "-q")
        self._git(repo, "config", "user.email", "e@e")
        self._git(repo, "config", "user.name", "e")
        self._git(repo, "add", "-A")
        self._git(repo, "commit", "-qm", "init")

        for phase in ("S0", "S1", "S2"):
            S.advance(change, phase)
        (change / "review.md").write_text("# Review\n\n## 结论\n\n`pass`\n", encoding="utf-8")
        S.advance(change, "S3")

        # 代码面必须有改动，否则 collect 按「什么都没做」拒绝
        with open(repo / "calc.py", "a", encoding="utf-8") as fh:
            fh.write("\n\ndef sub(a, b):\n    return a - b\n")

        proc = run_osw("run", "collect", "--repo", str(repo), "--change", "demo",
                       "--checks", "build,test")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(S.load(change)["current"], "S4")
        self.assertTrue((change / "checks.json").is_file())

    def test_run_collect_writes_defect_on_red(self):
        repo = make_repo(self.tmp / "repo", passing=False)
        change = make_change(repo, "demo")
        self._git(repo, "init", "-q")
        self._git(repo, "config", "user.email", "e@e")
        self._git(repo, "config", "user.name", "e")
        self._git(repo, "add", "-A")
        self._git(repo, "commit", "-qm", "init")
        for phase in ("S0", "S1", "S2"):
            S.advance(change, phase)
        (change / "review.md").write_text("# Review\n", encoding="utf-8")
        S.advance(change, "S3")
        with open(repo / "calc.py", "a", encoding="utf-8") as fh:
            fh.write("\n# change\n")

        proc = run_osw("run", "collect", "--repo", str(repo), "--change", "demo",
                       "--checks", "test")
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertTrue((change / "defect.md").is_file())
        self.assertEqual(S.load(change)["current"], "S3")


class ExternalCwdScopeTests(unittest.TestCase):
    """第 5 轮【高】N1：check 的 test 项必须锚定 --repo，不锚定进程 cwd。"""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="osw-extcwd-"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_failing_test_red_from_external_cwd(self):
        repo = make_repo(self.tmp / "repo", passing=False)
        outside = self.tmp / "elsewhere"
        outside.mkdir()
        proc = run_osw("check", "--repo", str(repo), "--profile", "core", cwd=outside)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("FAIL = test", proc.stdout)

    def test_green_test_pass_from_external_cwd(self):
        """绿仓从外部 cwd 跑也必须绿（不能因 cwd 无 tests/ 而记 not_evaluated）。"""
        repo = make_repo(self.tmp / "repo", passing=True)
        outside = self.tmp / "elsewhere"
        outside.mkdir()
        proc = run_osw("check", "--repo", str(repo), "--profile", "core", cwd=outside)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertNotIn("未评估 = test", proc.stdout)

    def test_learn_from_verdict_file_path(self):
        """第 5 轮【中】N2：verdict.json 文件写法不能被 resolve_change 拦死。"""
        repo = make_repo(self.tmp / "repo", passing=True)
        make_change(repo, "demo")
        vpath = repo / "openspec" / "changes" / "demo" / "verdict.json"
        vpath.write_text(json.dumps({
            "schema": "osw.verdict.v1", "verdict": "fail",
            "checks": [{"id": "test", "status": "fail", "rc": 1, "cmd": "x",
                        "out_sha256": "", "duration_ms": 0,
                        "detail": ["缺分页边界用例"]}],
        }), encoding="utf-8")
        outside = self.tmp / "elsewhere"
        outside.mkdir()
        proc = run_osw("learn", "--repo", str(repo),
                       "--from-verdict", str(vpath), cwd=outside)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        memory = (repo / ".osw" / "memory.md").read_text(encoding="utf-8")
        self.assertIn("缺分页边界用例", memory)

    def test_learn_from_verdict_dir_still_works(self):
        repo = make_repo(self.tmp / "repo", passing=True)
        make_change(repo, "demo")
        (repo / "openspec" / "changes" / "demo" / "verdict.json").write_text(
            json.dumps({"schema": "osw.verdict.v1", "verdict": "fail",
                        "checks": [{"id": "test", "status": "fail", "rc": 1, "cmd": "x",
                                    "out_sha256": "", "duration_ms": 0,
                                    "detail": ["缺分页边界用例"]}]}),
            encoding="utf-8")
        proc = run_osw("learn", "--repo", str(repo), "--from-verdict", "demo")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)


class VerdictIntegrityTests(unittest.TestCase):
    """第 4 轮验收【高】项：手改 verdict.json 不得绕过 S5/ship。"""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="osw-tamper-"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _reach_s4(self, repo: Path, change: Path) -> None:
        self._git = None
        for args in (["init", "-q"], ["config", "user.email", "e@e"],
                     ["config", "user.name", "e"], ["add", "-A"], ["commit", "-qm", "i"]):
            subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)
        for phase in ("S0", "S1", "S2"):
            S.advance(change, phase)
        (change / "review.md").write_text("# Review\n\n## 结论\n\n`pass`\n", encoding="utf-8")
        S.advance(change, "S3")
        (change / "checks.json").write_text("{}", encoding="utf-8")
        S.advance(change, "S4")

    def _verdict(self, top: str, review_status: str) -> dict:
        return {
            "schema": "osw.verdict.v1",
            "verdict": top,
            "checks": [
                {"id": "build", "status": "pass", "rc": 0, "cmd": "x",
                 "out_sha256": "a" * 64, "duration_ms": 1, "detail": []},
                {"id": "review", "status": review_status, "rc": None if review_status != "pass"
                 else 0, "cmd": "", "out_sha256": "", "duration_ms": 0, "detail": []},
            ],
            "blocking": [],
        }

    def test_s5_rejects_tampered_top_level_pass(self):
        """顶层手改成 pass 而明细仍是 not_evaluated ⇒ S5 拒绝（--force 也不行）。"""
        repo = make_repo(self.tmp / "repo", passing=True)
        change = make_change(repo, "demo")
        self._reach_s4(repo, change)
        (change / "verdict.json").write_text(
            json.dumps(self._verdict("pass", "not_evaluated")), encoding="utf-8")
        for force in (False, True):
            with self.assertRaises(S.StateError):
                S.advance(change, "S5", force=force)

    def test_ship_rejects_verdict_drift_after_s5(self):
        """S5 记录后再改 verdict.json ⇒ ship 拒绝（哈希对账），合法重跑才放行。"""
        repo = make_repo(self.tmp / "repo", passing=True)
        change = make_change(repo, "demo")
        self._reach_s4(repo, change)
        (change / "verdict.json").write_text(
            json.dumps(self._verdict("pass", "pass")), encoding="utf-8")
        S.advance(change, "S5")

        data = json.loads((change / "verdict.json").read_text(encoding="utf-8"))
        data["note"] = "tampered"
        (change / "verdict.json").write_text(json.dumps(data), encoding="utf-8")

        import osw_ship as SP

        approve_phase(change, "5")  # 先过决策门禁，才能测到哈希对账这一道
        with self.assertRaises(S.StateError) as ctx:
            SP.ship(change)
        self.assertIn("哈希不符", str(ctx.exception))

    def test_ship_derives_reviewed_from_checks(self):
        """MANIFEST 的 reviewed 由明细推导；--allow-unreviewed 记 false。"""
        repo = make_repo(self.tmp / "repo", passing=True)
        change = make_change(repo, "demo")
        self._reach_s4(repo, change)
        (change / "verdict.json").write_text(
            json.dumps(self._verdict("not_evaluated", "not_evaluated")), encoding="utf-8")
        S.advance(change, "S5")
        import osw_ship as SP

        approve_phase(change, "5")
        manifest = SP.ship(change, allow_unreviewed=True)
        self.assertIs(manifest["verdict"]["reviewed"], False)


class BuiltinReviewEmptyDodTests(unittest.TestCase):
    """第 4 轮【低】项：空 DoD 在 review check 也必须判红（与 packet 口径一致）。"""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name) / "repo"
        change = self.repo / "openspec" / "changes" / "demo"
        change.mkdir(parents=True)
        (change / "plan.md").write_text(
            "# Plan\n\n## Definition of Done（每条必须可判定）\n\n"
            "| id | Given | When | Then | 验证命令 |\n|----|-------|------|------|----------|\n",
            encoding="utf-8")
        self.change = change

    def tearDown(self):
        self.tmp.cleanup()

    def _run(self) -> subprocess.CompletedProcess:
        diff = Path(self.tmp.name) / "d.patch"
        diff.write_text("--- a/x.py\n+++ b/x.py\n@@ -1 +1 @@\n-a\n+b\n", encoding="utf-8")
        return run_osw("review", "check", "--repo", str(self.repo), "--change", "demo",
                       "--diff", str(diff))

    def test_empty_dod_blocks_builtin_review(self):
        proc = self._run()
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("无 DoD 条目", proc.stdout)
        review_md = self.change / "review.md"
        self.assertTrue(review_md.is_file())
        self.assertIn("dod_has_items=`false`", review_md.read_text(encoding="utf-8"))


class CleanErrorTests(unittest.TestCase):
    """第 4 轮【低】项：裸名不存在 ⇒ 干净单行错误，不抛 traceback。"""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="osw-err-"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _repo(self) -> Path:
        repo = make_repo(self.tmp / "repo", passing=True)
        make_change(repo, "demo")
        return repo

    def test_run_brief_unknown_name_is_clean(self):
        proc = run_osw("run", "brief", "--repo", str(self._repo()), "--change", "nope")
        self.assertEqual(proc.returncode, 2, proc.stdout + proc.stderr)
        self.assertIn("change 目录不存在", proc.stderr)
        self.assertNotIn("Traceback", proc.stderr)

    def test_ship_unknown_name_is_clean(self):
        proc = run_osw("ship", "--repo", str(self._repo()), "--change", "nope")
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("change 目录不存在", proc.stderr)
        self.assertNotIn("Traceback", proc.stderr)


class NotApplicableStatusTests(unittest.TestCase):
    """能力未启用 ⇒ N/A（设计性不适用），不再混进 SKIP（未生成）。"""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="osw-na-"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _repo(self) -> Path:
        repo = self.tmp / "repo"
        change = repo / "openspec" / "changes" / "demo"
        change.mkdir(parents=True)
        (change / ".openspec.yaml").write_text("name: demo\nstatus: aligned\n", encoding="utf-8")
        (change / "issue.md").write_text("# Issue\n", encoding="utf-8")
        (repo / "openspec" / "config.yaml").write_text("name: demo\n", encoding="utf-8")
        return repo

    def _status_of(self, fn) -> str:
        import verify as V

        report = V.Report()
        fn(str(self._repo()), V.load_cfg(str(ROOT)), report)
        return {name: status for name, status, _ in report.rows}[fn.__name__.replace(
            "check_", "").replace("_", "-")]

    def test_scope_is_na_without_capability(self):
        import verify as V

        self.assertEqual(self._status_of(V.check_scope), V.NA)

    def test_requirement_ledger_is_na_without_opt_in(self):
        import verify as V

        self.assertEqual(self._status_of(V.check_requirement_ledger), V.NA)


class TargetRepoFlowTests(unittest.TestCase):
    """脚手架 / 评审落盘 / S5 与发布的判定一致性。"""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="osw-flow-"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_new_scaffolds_plain_repo(self):
        """普通目录（无 openspec/）也能起步：自动补最小骨架。"""
        repo = self.tmp / "plain"
        repo.mkdir()
        proc = run_osw("new", "--target", str(repo), "--name", "demo", "--title", "演示")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        change = repo / "openspec" / "changes" / "demo"
        for name in ("issue.md", "plan.md", "design.md"):
            self.assertTrue((change / name).is_file(), name)
        self.assertTrue((repo / "openspec" / "config.yaml").is_file())
        self.assertIn("已补骨架", proc.stdout)

    def test_review_writes_review_md(self):
        repo = make_repo(self.tmp / "repo", passing=True)
        change = make_change(repo, "demo")
        diff = self.tmp / "d.patch"
        diff.write_text("--- a/calc.py\n+++ b/calc.py\n@@ -1 +1 @@\n-x\n+y\n", encoding="utf-8")
        proc = run_osw("review", "check", "--repo", str(repo), "--change", "demo",
                       "--diff", str(diff),
                       "--reviewer-cmd", f"{sys.executable} {SCRIPTS / 'osw_reviewer_stub.py'}")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        review_md = change / "review.md"
        self.assertTrue(review_md.is_file(), "review check 必须落 review.md（S3 必需产物）")
        text = review_md.read_text(encoding="utf-8")
        self.assertIn("## 结论", text)
        self.assertIn("评审包 sha256", text)

    def test_packet_rejects_missing_dod(self):
        repo = make_repo(self.tmp / "repo", passing=True)
        make_change(repo, "demo", dod=False)
        proc = run_osw("review", "packet", "--repo", str(repo), "--change", "demo")
        self.assertEqual(proc.returncode, 2, proc.stdout + proc.stderr)
        self.assertIn("无 DoD 条目", proc.stderr)

    def test_bare_change_name_resolves_under_changes(self):
        repo = make_repo(self.tmp / "repo", passing=True)
        change = make_change(repo, "my-change")
        proc = run_osw("review", "packet", "--repo", str(repo), "--change", "my-change")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        packet = json.loads(proc.stdout)
        self.assertTrue(packet["dod_present"])
        self.assertTrue(change.is_dir())

    def test_advance_s5_rejects_failed_verdict(self):
        repo = make_repo(self.tmp / "repo", passing=True)
        change = make_change(repo, "demo")
        for phase in ("S0", "S1", "S2", "S3", "S4"):
            if phase == "S3":
                (change / "review.md").write_text("# Review\n\n## 结论\n\npass\n", encoding="utf-8")
            if phase == "S4":
                (change / "checks.json").write_text("{}\n", encoding="utf-8")
            S.advance(change, phase)
        (change / "verdict.json").write_text(
            json.dumps({"schema": "osw.verdict.v1", "verdict": "fail", "checks": []}),
            encoding="utf-8")
        with self.assertRaises(S.StateError):
            S.advance(change, "S5")

    def test_ship_requires_explicit_allow_unreviewed(self):
        repo = make_repo(self.tmp / "repo", passing=True)
        change = make_change(repo, "demo")
        (change / "review.md").write_text("# Review\n\n## 结论\n\npass\n", encoding="utf-8")
        (change / "checks.json").write_text("{}\n", encoding="utf-8")
        for phase in ("S0", "S1", "S2", "S3", "S4"):
            S.advance(change, phase)
        (change / "verdict.json").write_text(json.dumps({
            "schema": "osw.verdict.v1",
            "verdict": "not_evaluated",
            "checks": [{"id": "test", "status": "pass"},
                       {"id": "review", "status": "not_evaluated"}],
        }), encoding="utf-8")
        S.advance(change, "S5")

        approve_phase(change, "5")
        proc = run_osw("ship", "--repo", str(repo), "--change", "demo")
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("not_evaluated", proc.stdout + proc.stderr)

        proc = run_osw("ship", "--repo", str(repo), "--change", "demo", "--allow-unreviewed")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        manifest = json.loads((change / "MANIFEST.json").read_text(encoding="utf-8"))
        self.assertIs(manifest["verdict"]["reviewed"], False)

    def test_ship_rejects_unreviewed_when_other_items_pending(self):
        """--allow-unreviewed 只覆盖冷评审缺失，不能顺手放过别的未评估项。"""
        repo = make_repo(self.tmp / "repo", passing=True)
        change = make_change(repo, "demo")
        (change / "review.md").write_text("# Review\n", encoding="utf-8")
        (change / "checks.json").write_text("{}\n", encoding="utf-8")
        for phase in ("S0", "S1", "S2", "S3", "S4"):
            S.advance(change, phase)
        (change / "verdict.json").write_text(json.dumps({
            "schema": "osw.verdict.v1",
            "verdict": "not_evaluated",
            "checks": [{"id": "test", "status": "not_evaluated"},
                       {"id": "review", "status": "not_evaluated"}],
        }), encoding="utf-8")
        S.advance(change, "S5")
        approve_phase(change, "5")
        proc = run_osw("ship", "--repo", str(repo), "--change", "demo", "--allow-unreviewed")
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("不止 review", proc.stdout + proc.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
