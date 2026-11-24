# 安装诊断与 CI/PR 入口

**目标**：让新环境能低成本判断"缺什么、会怎样降级"，让 CI 能复跑且不把未评估伪装成通过。
实现 = [`scripts/doctor.py`](../../scripts/doctor.py) / [`scripts/ci_check.py`](../../scripts/ci_check.py) /
[`.github/workflows/openspec-verify.yml`](../../.github/workflows/openspec-verify.yml)。

## 0. 目标业务仓安装 / 升级（targetctl）

```bash
python3 scripts/targetctl.py init    --target <target-repo>
python3 scripts/targetctl.py check   --target <target-repo> [--json]
python3 scripts/targetctl.py upgrade --target <target-repo> [--dry-run] [--on-conflict abort|skip|backup]
python3 scripts/targetctl.py uninstall --target <target-repo> --confirm [--dry-run]
```

- 安装落点 `<target>/.openspec-workflow/`，清单 `manifest.json` 记录 version、source revision 与每个文件 sha256；
- `check`：缺文件 ⇒ FAIL；本地修改/版本落后 ⇒ NOT EVALUATED；干净 ⇒ PASS；
- `upgrade`：默认遇“本地与上游都改”冲突 **abort**，不写任何文件；`backup` 先写 `.bak.<时间戳>` 再覆盖；
  `skip` 保留冲突并返回 2；不会静默覆盖用户内容；
- `uninstall`：只删清单内且未被本地修改的文件，保留本地修改并报告；需 `--confirm`。

## 1. 安装 / 环境诊断（只读）

```bash
python3 scripts/doctor.py                 # 人读
python3 scripts/doctor.py --json          # 机器可读
python3 scripts/doctor.py --host zcode --preview-install
python3 scripts/doctor.py --host zcode --preview-uninstall
```

检查项：

- Python ≥ 3.10、git、仓库必需文件与扩展 JSON 可解析；
- 规则集 `revision` 与运行时副本派生标记比对：
  副本缺失 ⇒ `SKIP`；副本存在但 **revision 落后** ⇒ `NOT EVALUATED` + 明确"运行时不生效"
  （未授权同步不是缺陷，不得判 `FAIL`）；
- 固定斜杠挂载（sdd / workflow-conductor / cross-capability-probe / business-closed-loop-check）
  及其 `disable-model-invocation: true`；
- 可选依赖：`tiktoken`（缺失 ⇒ 近似 token 法）、`yaml`、`mvn`/`java`（缺失 ⇒ Java 组 NOT EVALUATED）、
  `docker`（非必选）。

**状态优先级（单调升级，不得降级）**：`FAIL > NOT EVALUATED > SKIP > PASS`。
已判定的 `NOT EVALUATED` 不会被后续宿主未安装等 `SKIP` 覆盖；真实 `FAIL` 也不会被
`SKIP` / `NOT EVALUATED` 隐藏。典型：stale 副本 + 宿主未安装 ⇒ 总状态 `NOT EVALUATED`；
无 stale 副本 + 宿主未安装 ⇒ `SKIP`。

**支持宿主**：`cursor`（含 `~/.agents/skills` 别名）、`zcode`。其他宿主明确 **unsupported**，
不声称通用支持。

**不会做什么**：预览不写文件；不覆盖用户自定义配置；卸载不提供自动删除（只列目标）。
真正挂载仍由 `scripts/install-agent-runtime.sh` 执行。本机已做窄同步（不全量覆盖），详见
`docs/testing/evidence/flow-e2e/runtime-sync.log`；后续规则变更仍需重新同步。

## 2. CI 检查入口

```bash
python3 scripts/ci_check.py --config .openspec-ci.json          # 本仓库
python3 scripts/ci_check.py --config templates/ci-config.json   # 业务仓模板
python3 scripts/ci_check.py --config .openspec-ci.json --json   # 机器摘要
python3 scripts/ci_check.py --list                              # 列出检查
```

状态与退出码：

| 状态 | 含义 | 退出码贡献 |
|------|------|-----------|
| `PASS` | 命令退出 0 / verify 退出 0 | 不影响 |
| `FAIL` | 命令非 0（且不是约定的未评估码）/ verify 退出 1 | 必需项失败 ⇒ 1 |
| `NOT EVALUATED` | verify 退出 2；依赖缺失；项目未配置测试；显式 `not_evaluated_exit_codes` | 必需项 ⇒ 2 |
| `SKIP` | 不适用 | 必需项 ⇒ 2 |

**硬纪律**：任何 `FAIL`（包括 `required=false` 的检查）都会让 CI 失败；`required=false` 只让
`NOT EVALUATED`/`SKIP` 可容忍，不表示失败可忽略。`NOT EVALUATED` / `SKIP` 不转成 `PASS`；
`not_evaluated_policy.allowed` 只表示"允许未评估仍可合入"，摘要仍保留 NOT EVALUATED。

业务仓配置（复制 `templates/ci-config.json`）：

```json
{
  "project": {"language": "python", "test_commands": ["pytest -q"], "strict": true},
  "checks": [
    {"id": "workflow-verify", "kind": "workflow-verify", "arg": "all", "required": false},
    {"id": "project-tests", "kind": "project", "required": true},
    {"id": "java-kafka", "kind": "command", "command": "bash scripts/java-kafka-local.sh",
     "required": false, "requires": ["mvn", "java"]}
  ]
}
```

- `kind=verify`：以 `--root` 指定的业务仓为根跑工作流 `verify.py`（需业务仓也带工作流脚本）；
- `kind=workflow-verify`：在**工作流仓自身**跑 `verify.py`，不要求业务仓带工作流脚本；
  业务仓推荐用这一项，业务代码质量由 `kind=project` 负责；
- `kind=verify` 与 `kind=workflow-verify` 都按 0/1/2 映射；
- `kind=project`：跑配置里的 `test_commands`；为空时按 `language` 推导默认命令
  （python → unittest discover；java → `mvn -B -q test`；node → `npm test`），
  未配置且 language 不认识 ⇒ NOT EVALUATED；
- `project.strict=true` 时给 verify 加 `--strict`（advisory 缺口升 FAIL）；
  `selftest` 例外：它靠预期坏样本验证量具，不能被 strict 改变退出语义；
- `kind=command`：任意命令；`requires` 缺失 ⇒ NOT EVALUATED；`not_evaluated_exit_codes` 可把约定退出码映射为未评估。

CI 只报告**本次提交**的结果，不读取本地隐式状态。不自动发布、不自动合并、不推送。

## 3. GitHub Actions 与本地等价

[`.github/workflows/openspec-verify.yml`](../../.github/workflows/openspec-verify.yml)：

- 平台：GitHub Actions / ubuntu-latest / Python 3.12 / Java 21（可选，失败不阻断）；
- 等价本地命令：`python3 scripts/ci_check.py --config .openspec-ci.json`；
- 非 GitHub 平台：直接复用同一命令，不需要改工作流脚本。

本仓库当前 CI 结果为 `NOT EVALUATED` 属预期：`verify.py all` 在**无活动 change** 时业务组就是
NOT EVALUATED（退出 2），而 CI 不得把 2 当 pass。有活动 change 且门禁全过时才会是 `PASS`。

## 4. 已知限制

- 未在 GitHub 托管环境实跑工作流（本机无 GitHub runner）；只验证了本地等价命令与 YAML 结构。
- `doctor` 只做只读诊断；不自动修复权限/缺失依赖。
- 运行时副本已窄同步；若后续规则变更未同步，`revision` 诊断会提示"运行时不生效"，这不是缺陷。
