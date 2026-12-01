# 18 项全量回归错误的逐项闭环（supplementary closure）

**Base revision**: `e168234cea22f2657ecbe54e75e27962e38eae7f`（Gitee `origin/master`）+ 本轮未提交工作区改动
**日期**: 2026-12-01
**状态**: **CLOSED** —— 17 项 = 测试夹具（host stub 只覆盖 bootstrap）；1 项 = 沙箱能力声明不诚实（bwrap 未实现却 `enforced=True`）+ 测试未跳过。**0 项是审批门禁产品逻辑缺陷，0 项被改写为 PASS。**

## 1. 复现（修复前）

用户的 18 项分为 9 / 8 / 1。用 `CI=1` 让真实 `detect_host()` 返回 `ci`（与夹具固定的 `zcode` profile 冲突）即可精确复现前 17 项：

```bash
CI=1 python3 -m unittest tests.test_intent_gate tests.test_identity_verifier
# Ran 25 tests ... FAILED (errors=17)
```

原始输出见 `evidence/host-binding-repro-before.txt`。

| 组 | 数量 | 现象 | 首因 |
|----|------|------|------|
| `test_identity_verifier` | 9 | 读完 bootstrap 后、`make_request` 在 mock 外调用；真实宿主 ≠ profile 宿主 ⇒ `BLOCKED`、不写 `gate-request.json` ⇒ 测试辅助函数 `request_sha()` 读取时 `FileNotFoundError` | 测试夹具（test-candidate） |
| `test_intent_gate` | 7 | 同上，`make_request` 返回 `{"status":"BLOCKED"}`，无请求文件；随后的 `decide()` 读取请求文件 `FileNotFoundError` | 测试夹具（test-candidate） |
| `test_intent_gate.test_request_lists_gates_and_runner` | 1 | `make_request` 被宿主不一致阻止，返回 dict 无 `kind` 字段 ⇒ `KeyError: 'kind'` | 同上（test-candidate） |
| `test_workflow_runtime.test_sandbox_confines_writes_and_denies_network` | 1 | Linux 有 `bwrap` 时 `probe()["enforced"] == True`，但 `Sandbox.__enter__` 抛 `NotEvaluated("bubblewrap backend is not implemented")`；测试的 skip 条件因此不成立 | 产品能力声明（probe 谎报 enforced）+ 测试缺“后端未实现”跳过条件 |
| `test_intent_sandbox...test_probe_blocks_absolute_and_relative_label_reads`（同名环境项） | 1 | 测试把 `NOT VERIFIED != VERIFIED` 直接断言为失败；本机真实原因是 sandboxed Python 无法 import `encodings` | 测试断言形态（environment）+ 真实探测 |

**结论**：17 项的产物阻塞是**宿主绑定行为按设计生效**（`make_request`/`decide` 会重新探测宿主并在 profile 宿主变化时阻止），不是 17 个审批逻辑缺陷；测试只 mock 了 `bootstrap` 阶段的探测，属于夹具作用域错误。

## 2. 修复

### 2.1 测试夹具：把宿主固定到整个生命周期

- `tests/test_intent_gate.py`：`setUp` 用 `mock.patch.object(GT, "detect_host", ...)` 固定 `zcode` 直到 `tearDown`；需要测真实探测的 `test_detect_host_*` 改用模块导入时保存的 `REAL_DETECT_HOST`。
- `tests/test_identity_verifier.py`：`setUpModule` 固定宿主；`tearDownModule` 释放。
- **未修改产品侧的宿主绑定检查**：`make_request`/`decide` 仍会在宿主变化时 `BLOCKED`。

### 2.2 反向样本：保留产品行为可证伪覆盖

- `tests/test_intent_gate.GateTest.test_request_and_decide_block_on_host_change`：bootstrap 为 `zcode` 后切换到 `cursor` ⇒ `make_request` 返回 `BLOCKED` 且不产生请求文件；恢复 `zcode` 后请求成功；再切换到 `cursor` 调 `decide` ⇒ `BLOCKED`（问题含“宿主”）。
- `tests/test_identity_verifier.HostBindingTest.test_ready_request_blocks_decide_after_host_change`：请求已生成后切换宿主 ⇒ `decide` `BLOCKED`。

### 2.3 沙箱：能力声明与跳过条件

- `scripts/wf/sandbox.py::probe()` 增加 `implemented`，`enforced = available and implemented`；仅 `sandbox-exec` 视为已实现。bwrap 存在时：`available=True`、`implemented=False`、`enforced=False`、`note` 明确 “detected but not implemented”。
- `tests/test_workflow_runtime.py` 的沙箱测试改为 `skipTest(info.get("note"))`，不再把未实现后端当成可执行能力。
- `tests/test_intent_sandbox.py` 改为先执行真实 `probe_isolation`；未达 `VERIFIED` 时 `skipTest("真实 sandbox enforcement 未达成（NOT_EVALUATED）…")`，不再把环境未达 enforced 写成硬失败；不使用 mock 参数冒充隔离验证。
- 新增 `tests/test_sandbox_probe.py` 4 项：bwrap 可用但非强制、sandbox-exec 强制、无后端非强制、`Sandbox.enforced` 对 bwrap 为 false。
- `tests/_git_fixture.py` + 5 个 git 依赖测试：完整工作区正常运行；无 `.git`/缺 `54a890f` 历史时显式 skip（NOT_EVALUATED），不把缺历史记成源码缺陷；README §5 注明用 `git clone` 交付。

## 3. 修复后实测

```bash
CI=1 python3 -m unittest tests.test_intent_gate tests.test_identity_verifier tests.test_sandbox_probe
# Ran 31 tests ... OK

python3 -m unittest tests.test_intent_gate tests.test_identity_verifier tests.test_sandbox_probe tests.test_workflow_runtime.TestRunTests
# Ran 34 tests ... OK
```

全量（同一工作区，普通环境与 `CI=1` 各一次）：

| 命令 | 结果 |
|------|------|
| `python3 -m unittest discover -s tests -p 'test_*.py'` | **Ran 539 / failures=0 / skipped=6 / errors=0**，exit 0 |
| `CI=1 python3 -m unittest discover -s tests -p 'test_*.py'` | **Ran 539 / failures=0 / skipped=6 / errors=0**，exit 0 |
| 裸 ZIP（无 `.git`）全量 | **Ran 539 / failures=0 / skipped=11 / errors=0**，exit 0 |

sandbox 测试不再硬判失败：真实 `probe_isolation` 未达 `VERIFIED`（本机 sandboxed Python 无法 import `encodings`）时 skip 并标注 `NOT_EVALUATED`。裸 ZIP 下 5 个 worktree/Java impact 测试显式 skip；这不是源码缺陷。原始输出：`evidence/full-regression.txt`、`evidence/full-regression-ci.txt`、`evidence/bare-zip-regression.txt`、`evidence/sandbox-tests.txt`、`evidence/host-binding-tests-ci.txt`。

Linux + bwrap 模拟（patch `platform.system`/`shutil.which` 后运行原沙箱测试）：

```text
test_sandbox_confines_writes_and_denies_network ... skipped
'bwrap backend detected but not implemented; strong isolation NOT EVALUATED'
Ran 1 test ... OK (skipped=1)
```

输出见 `evidence/sandbox-bwrap-skip.txt`。

## 4. 门禁影响（未伪写新 baseline）

本轮为闭环更新了 `human-brief.md`（G2 被审集）与 `evidence/**`（G3 被审集），并对 `scripts/wf/sandbox.py` 与 3 个测试文件做了改动。按 `reconcile` 的 drift 规则，G2/G3 的旧 `pass` 不再成立，G4 的旧快照也不覆盖新增代码：

```bash
OPENSPEC_REQUIREMENT_HMAC_KEY_FILE=.flow/req-hmac.key python3 scripts/verify.py all
# PASS=41 FAIL=2 SKIP=2（exit 1）
# FAIL workpad：G2 1cdd2cff891c ≠ 复算；G3 32aa7904f1e2 ≠ 复算 ⇒ drift
# FAIL requirement-ledger：无真实人类 requirement_scope 批准
```

**未**把旧 hash 改写为新值，**未**把 drift 记为 pass。归档前需：

1. 重过 G2（Phase 2 QC；`human-brief.md` 变更）；
2. 重过 G3（Phase 3 出口；`evidence/**` 变更，含本轮测试证据）；
3. 对 `scripts/wf/sandbox.py` 与新增测试重过 G4（独立审查）。

## 5. 复跑命令汇总

```bash
# 三项修复 + 18 项 errors
python3 -m unittest tests.test_trusted_evidence_and_legacy tests.test_code_assets      # 70 OK
python3 -m unittest tests.test_identity_verifier tests.test_intent_gate tests.test_sandbox_probe   # 31 OK
CI=1 python3 -m unittest tests.test_identity_verifier tests.test_intent_gate            # 27 OK

# 单点隔离测试（macOS sandbox-exec；Linux bwrap 会按能力 skip）
python3 -m unittest tests.test_workflow_runtime.TestRunTests.test_sandbox_confines_writes_and_denies_network

# 全量 / Runtime
python3 -m unittest discover -s tests -p 'test_*.py'   # 539 / 0 errors / 0 failures / 6 skipped
(cd runtime/cline && node --test worker.test.mjs protocol.test.mjs)  # 25 pass

# FH12 真实 SIGKILL
python3 -m unittest tests.test_fault_injection.ResumeTests.test_os_sigkill_after_candidate_then_resume_without_model
```

裸 ZIP（无 `.git`）：同一全量命令 → 539 / 0 failures / 11 skipped；5 个 git 依赖测试 skip，不应计为源码缺陷。

## 6. 边界与未覆盖

- 本轮复现的是 `CI=1` 下的同一 17 项机制；用户原始日志若含其它环境变量组合，结论按同一机制适用，但未逐条比对用户机器上的 18 条 traceback。
- macOS 上 `test_intent_sandbox` 现在是 `NOT_EVALUATED`（skip），不是 PASS；需要允许 sandboxed 读的主机（或关闭 DLP）才能转为 PASS。
- 裸 ZIP 下 5 个 git 历史/工作区测试为 `NOT_EVALUATED`（skip），不是 PASS；需要完整 `git clone` 才能验证。
- 本轮没有新增/修改审批门禁产品逻辑；宿主切换阻止行为由两个反向样本持续覆盖。
