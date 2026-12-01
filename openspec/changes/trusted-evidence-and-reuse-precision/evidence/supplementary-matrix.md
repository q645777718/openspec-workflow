# 补充验收矩阵（supplementary acceptance）

**Base revision**: `e168234`（Gitee `origin/master`）
**Reference environment**: macOS 26.5.1 arm64 · Python 3.13.13 · git 2.50.1 · Node 24.16.0 · CodeGraph 1.6.4
**原则**: PASS / FAIL / NOT_EVALUATED 三态互斥；NE 不转 PASS；不伪造用户/宿主/模型/Docker/故障记录。

| 项 | 结论 | 实测证据 | 缺口 / 所需条件 |
|----|------|----------|-----------------|
| 全量 Python 回归（参考环境） | PASS（0 errors / 0 failures / 6 skip / exit 0） | `evidence/full-regression.txt`：`Ran 543 / 0 errors / 6 skipped`；`CI=1` 复跑同结果 | 原 sandbox 失败已改为“真实探测未达则 skip”；不再硬判失败 |
| 裸 ZIP（无 `.git`）回归 | PASS（0 errors / 0 failures / 11 skip / exit 0） | `evidence/bare-zip-regression.txt`：worktree/Java impact 5 项显式 skip | 需用 `git clone` 的完整工作区；README §5 已注明。不得把缺历史记成源码缺陷 |
| 全量 Python 回归的 18 errors | **CLOSED**（17 = 测试夹具 / 1 = 沙箱能力声明+跳过条件；0 产品门禁缺陷） | `evidence/eighteen-errors-closure.md`；修复前 `CI=1` 精确复现 17 errors（`host-binding-repro-before.txt`），修复后 31 OK（`host-binding-tests-ci.txt`） | Linux+bwrap 的 skip 由 `sandbox-bwrap-skip.txt` 证明；未逐条比对用户机器原始 traceback |
| 环境差异：无 git | 分类为环境 | 22 errors（`supplementary-error-triage.md` §2） | 安装 git |
| 环境差异：无 `.git` | 分类为环境 | 6 failures | 使用 git clone |
| 环境差异：Python 3.9 | 不支持的解释器 | 2 failures | 使用 Python 3.13 |
| 环境差异：Windows / 无 fcntl | 已修复可移植性（导入不再失败）；未在 Windows 实测 | `scripts/wf/audit.py` 回退 + `test_file_lock_fallback_without_fcntl` | 需 Windows 环境复跑 |
| FH07 宿主交互真实人工 | **PASS（单次 L3 验收范围决策）** | `evidence/acceptance-2026-12-01/fh07-fh11-real-popup.txt`：`dec-1759baa6fe614e6a` APPROVED，native-tool/H3，challenge/hash 绑定；`fh07-negative-binding.txt` 重放/跨 Run/错误 challenge 拒绝 | identity_verified=false（native-tool 只证明宿主通道）；其它产品级决策未测 |
| FH09 真实用户 A–I 访谈 | **NOT_EVALUATED** | `evidence/fh09-user-interview-status.md`；`req_ctl status` exit 2 | 真实用户多轮回答 + 真实 `requirement_scope` 批准 |
| FH10 CodeGraph 真实消费 | **PASS**（Phase 2/4 实际注入） | `evidence/fh10-codegraph.txt`：codegraph OK / 20 hits / version 1.6.4 / pin match / context layers 9 | 仅覆盖 Phase 2/4 注入；其它阶段为 Context 组装层面的项目认知，不宣称全阶段 |
| FH11 全宿主人工决策 | **ZCode PASS（单宿主）/ 多宿主 NOT_EVALUATED** | `evidence/acceptance-2026-12-01/fh07-fh11-real-popup.txt`（ZCode 真实弹窗 APPROVED）；`fh11-zcode-adapter.txt`（6 OK） | Cursor/Claude/Codex/Cline 未实测；不推广 ZCode 单宿主 |
| FH12 OS 级 SIGKILL 恢复 | **PASS**（OS kill 已执行并修复 stale worktree） | `evidence/fh12-os-kill.txt`：`Ran 1 / OK`；`evidence/fh12-os-kill-summary.md` | 不含断电/多进程同时恢复 |
| A01–A12 原始条款 | **NOT_EVALUATED（全部）** | `evidence/a01-a12-source-status.md` | 需原始条款全文/冻结哈希/书面授权；派生表不得冒充 |
| Docker 集成测试 | **NOT_EVALUATED** | `evidence/skipped-env-tests.txt`：2 skipped；`docker` 命令不存在 | 安装 Docker Desktop/daemon + `OPENSPEC_DOCKER_TESTS=1` |
| 真实模型测试 | **NOT_EVALUATED** | 同上：3 skipped；`OPENSPEC_REAL_MODEL` 与 provider 凭证未设置 | 提供模型端点/密钥 + `OPENSPEC_REAL_MODEL=1` |
| sandbox 测试 | **NOT_EVALUATED（skip）**；Linux+bwrap 场景同样 skip | `evidence/sandbox-tests.txt`：真实 probe 未达 `VERIFIED`（sandboxed Python 无法 import `encodings`）→ `skipped`；`evidence/sandbox-bwrap-skip.txt`：bwrap 未实现 → skip | macOS 需允许 sandboxed 读的主机（或关闭 DLP）复跑；不应用 mock 冒充 |
| Cline Runtime（Node） | **PASS** | `evidence/cline-runtime-tests.txt`：25/25 / exit 0 | 仅协议/worker；真实 SDK 模型未跑 |

## 结论声明

本矩阵只对上述覆盖范围成立。FH07/FH09/FH11/A01–A12 仍为 NOT_EVALUATED，不得据本表推断为通过；18 项 errors 已按“17 测试夹具 + 1 沙箱探测/跳过条件”闭环，但没有逐条比对用户机器的原始 traceback。裸 ZIP 的 5 个 skip 与 sandbox 的 `NOT_EVALUATED` 都不得计为 PASS。`PASS` 不等于“没有其它问题”。
