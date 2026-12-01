# 全量回归错误分类（supplementary error triage）

**Base revision**: `e168234cea22f2657ecbe54e75e27962e38eae7f`（Gitee `origin/master`；本地 0 ahead / 0 behind）
**Reference environment**: macOS 26.5.1 arm64 · Python 3.13.13（Anaconda）· git 2.50.1 · Node v24.16.0 · CodeGraph 1.6.4
**Command**: `python -m unittest discover -s tests -p 'test_*.py'`

## 1. 参考环境实测

| 场景 | 结果 | 结论 |
|------|------|------|
| 当前工作树（clean，HEAD=e168234 之后新增本 change 证据前的基线） | `Ran 525 / failures=1 / skipped=5 / errors=0`，exit 1 | 0 errors |
| 宿主夹具 + 沙箱能力修复后（本轮） | `Ran 555 / failures=0 / skipped=5 / errors=0`，exit 0 | 0 errors；sandbox 测试按真实探测 skip |
| 同上，强制 `CI=1`（真实宿主探测返回 `ci`） | `Ran 555 / failures=0 / skipped=5 / errors=0`，exit 0 | 0 errors；修复前该场景精确复现 17 项 |
| 全新 clone（无 `.flow`/`.codegraph`/`.openspec` 忽略态） | `Ran 525 / failures=1 / skipped=5 / errors=0` | 该基线快照的 sandbox 测试仍为旧断言；当前树已改为 skip |
| 裸 ZIP（无 `.git`） | `Ran 555 / failures=0 / skipped=11 / errors=0`，exit 0 | 5 个 git 依赖测试显式 skip（NOT_EVALUATED） |

> 18 项中的前 17 项在 `CI=1` 下精确复现并已闭环；第 18 项是 Linux+bwrap 的后端能力/跳过条件问题。参考环境与全新 clone 均无 errors。

## 2. 可复现的环境差异（不是产品代码缺陷）

| 场景 | 实测结果 | 分类 | 所需环境 |
|------|----------|------|----------|
| `git` 不在 PATH | `Ran 525 / failures=14 / errors=22 / skipped=5`；controller/worktree/codegraph/decision 测试大量 ERROR | **环境**：git 是硬依赖 | 安装 git 并加入 PATH |
| 存在 git 但仓库根无 `.git` | 修复前 `Ran 525 / failures=6`；修复后 `Ran 555 / failures=0 / skipped=11`，exit 0 | **环境**：需要 git 工作区/历史；相关测试已显式 skip | 使用 `git clone` 而非源码压缩包（README 已注明） |
| Python 3.9.6 | `Ran 525 / failures=2 / errors=0`；doctor stale-copy 两项失败 | **不支持的解释器**（项目以 3.13 验证；3.9 非目标） | Python 3.13（或项目声明的最低版本） |
| 无 git 用户身份（`user.useConfigOnly=true`） | `Ran 525 / failures=1 / skipped=5 / errors=0` | 不是本次原因 | — |
| Windows / 无 `fcntl`（推测类，未在 Windows 实测） | `wf.audit` 顶层 `import fcntl` 会在 Windows 于导入期失败 | 已改为 `try/except` + `msvcrt.locking` 回退（macOS/Linux 行为不变）；新增 `test_file_lock_fallback_without_fcntl`；OS kill 测试在无 `SIGKILL` 的平台 skip | 需 Windows 环境复跑确认 |

## 3. 用户报告的 18 项 errors（已逐项闭环）

**状态：CLOSED**。用户给出的分组（9 + 8 + 1）在 `CI=1` 下精确复现前 17 项，逐项分类如下。**0 项是审批门禁产品逻辑缺陷**；证据与修复见 `evidence/eighteen-errors-closure.md`。

| 组 | 数量 | error 类型 | 首因 | 判定 | 动作 |
|----|------|-----------|------|------|------|
| `test_identity_verifier` | 9 | `FileNotFoundError: gate/gate-request.json` | 夹具只在 `bootstrap` 内 mock `detect_host`；之后的 `make_request` 走真实宿主，`CI`/其它宿主与夹具的 `zcode` profile 不一致 ⇒ BLOCKED 且不写请求文件 | **test-candidate** | 固定宿主覆盖整个测试生命周期（`setUpModule`），不改产品侧宿主绑定 |
| `test_intent_gate` | 7 | 同上 `FileNotFoundError` | 同上（`make_request`/`decide` 在 mock 外重探测宿主） | **test-candidate** | `setUp` 固定宿主；探测测试改用 `REAL_DETECT_HOST` |
| `test_intent_gate.test_request_lists_gates_and_runner` | 1 | `KeyError: 'kind'` | 同上：`make_request` 返回 `{"status":"BLOCKED"}`，无 `kind` | **test-candidate** | 同上 |
| `test_workflow_runtime.test_sandbox_confines_writes_and_denies_network` | 1 | `NotEvaluated: bubblewrap backend is not implemented` | `probe()["enforced"]` 对未实现的 bwrap 也返回 True，测试 skip 条件失效；`Sandbox.__enter__` 拒绝伪隔离 | **product-candidate（能力声明不诚实）+ test 缺跳过条件** | `probe()` 增加 `implemented`，`enforced = available and implemented`；测试按 `note` skip |
| `test_intent_sandbox...test_probe_blocks_absolute_and_relative_label_reads`（同名环境项） | 1 | `NOT VERIFIED != VERIFIED`（sandboxed Python 无法 import `encodings`） | 测试把环境未达 enforced 写成硬失败 | **environment / test 断言形态** | 先执行真实 `probe_isolation`；未达 `VERIFIED` 时 skip 并标注 `NOT_EVALUATED`；不使用 mock 参数冒充 |

**反向验证（产品行为未削弱）**：
- `test_request_and_decide_block_on_host_change`：profile 为 `zcode` 时切到 `cursor` ⇒ `make_request` BLOCKED 且无请求文件；恢复后再切宿主 ⇒ `decide` BLOCKED（含“宿主”问题项）。
- `test_ready_request_blocks_decide_after_host_change`：请求生成后切换宿主 ⇒ `decide` BLOCKED。

**复现与修复后实测**：

```bash
# base e168234 的临时 worktree（修复前）
CI=1 python3 -m unittest tests.test_intent_gate tests.test_identity_verifier
# Ran 25 ... FAILED (errors=17)

# 当前工作区（修复后）
CI=1 python3 -m unittest tests.test_intent_gate tests.test_identity_verifier tests.test_sandbox_probe
# Ran 31 ... OK
```

原始输出：`host-binding-repro-before.txt` / `host-binding-tests-ci.txt`。Linux+bwrap 模拟下沙箱测试已跳过：`sandbox-bwrap-skip.txt`。

## 4. 本轮新增的真实修复（不是对 18 errors 的猜测）

OS 级 SIGKILL 恢复测试暴露了一个真实缺陷：硬杀控制器后，任务 worktree 仍被 git 标记占用，`resume` 无法重新创建 worktree。已在 `scripts/workflow_ctl.py` 的 `Worktree.__enter__` 中增加**仅针对该 change/task 分支**的 stale worktree 清理与 `git worktree prune`；新增 `tests.test_fault_injection.ResumeTests.test_os_sigkill_after_candidate_then_resume_without_model`，实测通过。详见 `evidence/fh12-os-kill-summary.md`。

## 5. 可复跑分类器

```bash
python3 scripts/classify_unittest_errors.py --log <unittest-output.txt>
python3 scripts/classify_unittest_errors.py --log <unittest-output.txt> --json
```

- 不运行测试、不改判定；只解析 `ERROR:`/`FAIL:` 块，输出 `code-candidate` / `test-candidate` / `env:git|shell|docker|codegraph|sandbox|platform|permission|dependency` / `gate:not-evaluated` / `assertion` / `unknown`。
- 演示：`evidence/error-classifier-nogit.txt`（无 git 日志 36 块 → env:git/shell/codegraph）与 `evidence/error-classifier-full.txt`（本机全量 → 1 个 env:sandbox）。
- 自测：`python -m unittest tests.test_classify_unittest_errors` → 6 OK。
