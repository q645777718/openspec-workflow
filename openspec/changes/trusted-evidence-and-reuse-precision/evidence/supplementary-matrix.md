# 补充验收矩阵（supplementary acceptance）

**Base revision**: `e168234`（Gitee `origin/master`）
**Reference environment**: macOS 26.5.1 arm64 · Python 3.13.13 · git 2.50.1 · Node 24.16.0 · CodeGraph 1.6.4
**原则**: PASS / FAIL / NOT_EVALUATED 三态互斥；NE 不转 PASS；不伪造用户/宿主/模型/Docker/故障记录。

| 项 | 结论 | 实测证据 | 缺口 / 所需条件 |
|----|------|----------|-----------------|
| 全量 Python 回归（参考环境） | PASS（0 errors / 1 既存环境 failure / 5 skip） | `evidence/full-regression.txt`：`Ran 539 / failures=1 / skipped=5`；`CI=1` 复跑同结果 | 唯一 failure 为 sandbox 读探测，基线同样失败 |
| 全量 Python 回归的 18 errors | **CLOSED**（17 = 测试夹具 / 1 = 沙箱能力声明+跳过条件；0 产品门禁缺陷） | `evidence/eighteen-errors-closure.md`；修复前 `CI=1` 精确复现 17 errors（`host-binding-repro-before.txt`），修复后 31 OK（`host-binding-tests-ci.txt`） | Linux+bwrap 的 skip 由 `sandbox-bwrap-skip.txt` 证明；未逐条比对用户机器原始 traceback |
| 环境差异：无 git | 分类为环境 | 22 errors（`supplementary-error-triage.md` §2） | 安装 git |
| 环境差异：无 `.git` | 分类为环境 | 6 failures | 使用 git clone |
| 环境差异：Python 3.9 | 不支持的解释器 | 2 failures | 使用 Python 3.13 |
| 环境差异：Windows / 无 fcntl | 已修复可移植性（导入不再失败）；未在 Windows 实测 | `scripts/wf/audit.py` 回退 + `test_file_lock_fallback_without_fcntl` | 需 Windows 环境复跑 |
| FH09 真实用户 A–I 访谈 | **NOT_EVALUATED** | `evidence/fh09-user-interview-status.md`；`req_ctl status` exit 2 | 真实用户多轮回答 + 真实 `requirement_scope` 批准 |
| FH10 CodeGraph 真实消费 | **PASS**（Phase 2/4 实际注入） | `evidence/fh10-codegraph.txt`：codegraph OK / 20 hits / version 1.6.4 / pin match / context layers 9 | 仅覆盖 Phase 2/4 注入；其它阶段为 Context 组装层面的项目认知，不宣称全阶段 |
| FH11 全宿主人工决策 | **PARTIAL / NOT_EVALUATED** | `evidence/host-probe.json`；`evidence/fh11-zcode-adapter.txt`（6 OK） | ZCode 仅能力探测；真实弹窗与 Cursor/Claude/Codex/Cline 未实测 |
| FH12 OS 级 SIGKILL 恢复 | **PASS**（OS kill 已执行并修复 stale worktree） | `evidence/fh12-os-kill.txt`：`Ran 1 / OK`；`evidence/fh12-os-kill-summary.md` | 不含断电/多进程同时恢复 |
| A01–A12 原始条款 | **NOT_EVALUATED（全部）** | `evidence/a01-a12-source-status.md` | 需原始条款全文/冻结哈希/书面授权；派生表不得冒充 |
| Docker 集成测试 | **NOT_EVALUATED** | `evidence/skipped-env-tests.txt`：2 skipped；`docker` 命令不存在 | 安装 Docker Desktop/daemon + `OPENSPEC_DOCKER_TESTS=1` |
| 真实模型测试 | **NOT_EVALUATED** | 同上：3 skipped；`OPENSPEC_REAL_MODEL` 与 provider 凭证未设置 | 提供模型端点/密钥 + `OPENSPEC_REAL_MODEL=1` |
| sandbox 测试 | FAIL（既存环境）；Linux+bwrap 场景已改为显式 skip | `evidence/sandbox-tests.txt`：`NOT VERIFIED != VERIFIED`；`evidence/sandbox-bwrap-skip.txt`：`bwrap ... not implemented → skipped` | macOS sandbox 读探测需允许 sandboxed 读的主机（或关闭 DLP）复跑 |
| Cline Runtime（Node） | **PASS** | `evidence/cline-runtime-tests.txt`：25/25 / exit 0 | 仅协议/worker；真实 SDK 模型未跑 |

## 结论声明

本矩阵只对上述覆盖范围成立。FH09/FH11/A01–A12 仍为 NOT_EVALUATED，不得据本表推断为通过；18 项 errors 已按“17 测试夹具 + 1 能力声明/跳过条件”闭环，但没有逐条比对用户机器的原始 traceback。`PASS` 不等于“没有其它问题”。
