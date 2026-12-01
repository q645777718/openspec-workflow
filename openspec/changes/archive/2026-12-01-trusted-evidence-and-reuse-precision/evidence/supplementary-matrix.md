# 补充验收矩阵（supplementary acceptance）

**Base revision**: `e168234`（Gitee `origin/master`）
**Reference environment**: macOS 26.5.1 arm64 · Python 3.13.13 · git 2.50.1 · Node 24.16.0 · CodeGraph 1.6.4
**原则**: PASS / FAIL / NOT_EVALUATED 三态互斥；NE 不转 PASS；不伪造用户/宿主/模型/Docker/故障记录。

| 项 | 结论 | 实测证据 | 缺口 / 所需条件 |
|----|------|----------|-----------------|
| 全量 Python 回归（参考环境） | PASS（0 errors / 0 failures / 5 skip / exit 0） | `evidence/full-regression.txt`：`Ran 555 / 0 errors / 5 skipped`；`CI=1` 复跑同结果 | 原 sandbox 失败已改为“真实探测未达则 skip”；不再硬判失败 |
| 裸 ZIP（无 `.git`）回归 | PASS（0 errors / 0 failures / 11 skip / exit 0） | `evidence/bare-zip-regression.txt`：worktree/Java impact 5 项显式 skip | 需用 `git clone` 的完整工作区；README §5 已注明。不得把缺历史记成源码缺陷 |
| 全量 Python 回归的 18 errors | **CLOSED**（17 = 测试夹具 / 1 = 沙箱能力声明+跳过条件；0 产品门禁缺陷） | `evidence/eighteen-errors-closure.md`；修复前 `CI=1` 精确复现 17 errors（`host-binding-repro-before.txt`），修复后 31 OK（`host-binding-tests-ci.txt`） | Linux+bwrap 的 skip 由 `sandbox-bwrap-skip.txt` 证明；未逐条比对用户机器原始 traceback |
| 环境差异：无 git | 分类为环境 | 22 errors（`supplementary-error-triage.md` §2） | 安装 git |
| 环境差异：无 `.git` | 分类为环境 | 6 failures | 使用 git clone |
| 环境差异：Python 3.9 | 不支持的解释器 | 2 failures | 使用 Python 3.13 |
| 环境差异：Windows / 无 fcntl | 已修复可移植性（导入不再失败）；未在 Windows 实测 | `scripts/wf/audit.py` 回退 + `test_file_lock_fallback_without_fcntl` | 需 Windows 环境复跑 |
| FH07 宿主交互真实人工 | **PASS（单次 L3 验收范围决策）** | `evidence/acceptance-2026-12-01/fh07-fh11-real-popup.txt`：`dec-1759baa6fe614e6a` APPROVED，native-tool/H3，challenge/hash 绑定；`fh07-negative-binding.txt` 重放/跨 Run/错误 challenge 拒绝 | identity_verified=false（native-tool 只证明宿主通道）；其它产品级决策未测 |
| FH09 真实用户 A–I 访谈 | **PASS** | `evidence/fh09-user-interview-status.md`；`fh09-a-i-behavior.txt` 9/9；核心基线已签名 | 逐轮未单独 decision 绑定；identity_verified=false |
| FH10 CodeGraph 真实消费 | **PASS**（Phase 0/1/3/5 flow_gate + 2/4 注入） | `fh10-final-phase-*.txt`；`fh10-summary.md` | 已覆盖全部阶段 |
| FH11 全宿主人工决策 | **ZCode PASS（单宿主）/ 多宿主 NOT_EVALUATED** | `evidence/acceptance-2026-12-01/fh07-fh11-real-popup.txt`（ZCode 真实弹窗 APPROVED）；`fh11-zcode-adapter.txt`（6 OK） | Cursor/Claude/Codex/Cline 未实测；不推广 ZCode 单宿主 |
| FH12 故障恢复 | **PASS**（单进程 SIGKILL + 双进程并发 resume） | `fh12-sigkill.txt`、`fh12-multiprocess.txt` | 断电/FS 损坏/跨机 NE（用户选择） |
| A01–A12 | **PARTIAL / 逐行** | `a01-a12-authorization.md`、`a01-a12-matrix.md` | 用户授权派生表；A03/A09/A12 NE、A11 PARTIAL |
| Docker 集成测试 | **NOT_EVALUATED** | `evidence/skipped-env-tests.txt`：2 skipped；`docker` 命令不存在 | 安装 Docker Desktop/daemon + `OPENSPEC_DOCKER_TESTS=1` |
| 真实模型测试 | **NOT_EVALUATED** | 同上：3 skipped；`OPENSPEC_REAL_MODEL` 与 provider 凭证未设置 | 提供模型端点/密钥 + `OPENSPEC_REAL_MODEL=1` |
| sandbox 测试 | **PASS（macOS 真实 enforcement 4/4）** | `tests.test_intent_sandbox`；`macos-sandbox-enforcement.txt` | Linux+bwrap 仍按能力声明 skip |
| Cline Runtime（Node） | **PASS** | `evidence/cline-runtime-tests.txt`：25/25 / exit 0 | 仅协议/worker；真实 SDK 模型未跑 |

## 结论声明

本矩阵只对上述覆盖范围成立。FH11 多宿主、FH12 断电/FS/跨机、A01–A12 的 NE/PARTIAL 行不得据本表推断为通过；18 项 errors 已闭环，但没有逐条比对用户机器的原始 traceback。裸 ZIP 的 git 依赖 skip 不得计为 PASS。`PASS` 不等于“没有其它问题”。
