# OpenSpec Workflow · 个人开发 Harness

**一个让开发者驾驭 agent 干活、而"完成"由证据说话的个人研发工具链。**

五循环全部可执行、可复算：**认知 → 计划 → 执行 → 验证 → 记忆**。
你只在两个点介入：需求签字、验收抽查；其余由 `osw` 命令面与 agent 完成。

> 旧版（组织级多专家流水线）完整文档移至 [docs/legacy-README.md](docs/legacy-README.md)。

## 一屏上手：5 条命令

| 命令 | 干什么 | 人工介入 |
|---|---|---|
| `osw new` | 3 文件脚手架（issue / plan / design）+ 初始化阶段状态机 | 填 plan.md 的 DoD |
| `osw next` | 告诉 agent **现在只该看什么**（不给未来阶段） | — |
| `osw run` | brief → 执行 → collect：绿自动进 S4，红写 defect 回流 | 收口前看 diff |
| `osw check` / `osw verify` | 工作树自检（fast/core/full）/ **冷上下文验收**（隔离 worktree + 白名单 + 基线差分） | **抽查复跑 1 条 check** |
| `osw ship` | verdict=pass 才放行：MANIFEST → 归档冻结 → 经验沉淀 | — |

**2 个人工卡点**：S1 的 plan.md **DoD 签字**（只有你知道"这是不是我要的"）；S5 的**验收抽查复跑**（随手跑一条 verdict 里的命令，复现不了即作废）。

## 3 分钟开始

```bash
git clone <本仓库> && cd openspec-workflow
python3 -c 'import sys; assert sys.version_info >= (3,10), "need Python >= 3.10"'  # macOS 自带 python3 常为 3.9
python3.12 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
.venv/bin/python scripts/verify.py bootstrap   # 新 clone 首次：生成画像/架构画像/索引时间戳
(cd runtime/cline && npm ci --ignore-scripts)  # 仅 `osw run auto`（Cline 驱动）需要；其余命令可跳过

# osw 是「对着你的项目跑」的命令：在目标仓里执行，或显式 --repo 指定
export OSW=".venv/bin/python $PWD/scripts/osw.py"   # 工具仓路径（不是目标仓）
cd /path/to/repo

$OSW new  --name my-change --title "一句话需求"      # 无 openspec/ 会自动补最小骨架
$OSW next --change my-change                        # 裸名即可，自动解析到 openspec/changes/
# …按 brief 干活…
$OSW check  --profile core --out openspec/changes/my-change/checks.json
$OSW verify --change my-change --out openspec/changes/my-change/verdict.json \
            --reviewer-cmd '<独立评审命令>'           # 不给评审方 ⇒ 如实 not_evaluated
$OSW review check --change my-change --reviewer-cmd '<独立评审命令>'  # 落 review.md
$OSW ship  --change my-change                       # verdict≠pass 时拒绝
```

**作用域**：`check` / `verify` / `learn` / `review` / `ship` 一律作用于**目标仓**
（优先级：`--repo` > `$OSW_REPO` > 当前目录向上找到的 `openspec/` 仓）。
不在任何 openspec 仓内会直接报错，**不会**悄悄改去检查工具仓。

**自检（可选但推荐）**：

```bash
python3 scripts/verify.py bootstrap    # 新 clone 首次：生成 .openspec 画像/架构画像/索引时间戳
python3 scripts/verify.py all          # 全量可复跑校验
python3 scripts/verify.py selftest     # 量具自证（夹具全过才算可算）
.venv/bin/python -m pytest -q tests/   # 应全通过（0 failed）；不要依赖具体条数
```

## 完整命令面（9 个）

```bash
osw new      # 3 文件脚手架 + 状态机          osw state   # 阶段状态机（advance/verify/freeze）
osw next     # 当前阶段上下文供给             osw check   # fast/core/full 分级自检
osw run      # 执行循环（brief/collect/auto） osw verify  # 冷上下文验收（--baseline-ref）
osw review   # 冷评审协议（packet/check）     osw ship    # 发布收口（MANIFEST+冻结+记忆）
osw learn    # 记忆循环（跨 change 经验）
```

## 为什么可信（而不是"agent 说做完了"）

- **不可跳步**：阶段状态机 `.harness/state.json`，缺产物/跳步/回退一律拒绝
- **验收不可自证**：`osw verify` 在独立 worktree + 白名单输入（design/会话历史不进验收方）+ 每条结论带 `cmd/rc/sha256`，编造证据路径直接判违规
- **基线差分**：历史红降级 `known_failure` 不阻断，只对"本次引入的红"负责
- ** Maker ≠ Checker**：`osw review` 冷评审协议，结论必须引用改动集内 `path:line`

## 评审默认值：内置机械评审

`osw verify` / `osw review check` 不给 `--reviewer-cmd` 时，默认用**内置机械评审**
（`scripts/osw_review_mech.py`）：只判**可机判**项 —— 合并冲突标记、调试断点残留、
密钥/私钥、测试净删除、二进制补丁。命中即 `return`，证据定位到 `path:line`。

它**不是语义评审**：设计合理性、覆盖充分性、命名可读性仍需模型评审或人工抽查。
`verdict.json` 与 `review.md` 都会写明 `mechanism=builtin-mechanical` 及未覆盖范围。

- 换更强的评审：`--reviewer-cmd '<读 stdin 评审包、写 stdout 结论的命令>'`
- 完全不评审：`--no-review` ⇒ `review=not_evaluated`，`osw ship` 需 `--allow-unreviewed`，
  且 MANIFEST 记 `reviewed=false`（留痕，不伪装成已审）

## SKIP 与 N/A 的区别

`verify.py all` 汇总行形如 `PASS=44 FAIL=0 SKIP=0 N/A=3`：

| 标记 | 含义 | 该怎么处理 |
|---|---|---|
| `SKIP` | **未生成**（如 `.openspec` 画像、`.codegraph` 时间戳） | 跑 `verify.py bootstrap`；未消除时退出码为 2 |
| `N/A` | **设计性不适用**（该 capability 未启用，如 scope / requirement-ledger / reuse-first） | 无需处理；不计入通过，也不判失败 |

退出码口径（别混用两个命令的语义）：

- `verify.py all`：**只由 FAIL 决定** —— `0` = 无 FAIL（SKIP/N/A 如实打印，不改变退出码），
  `1` = 有 FAIL，`2` = 某组一项都没被评估（如宿主副本缺失 ⇒ `revision` SKIP）。
  因此看到 `SKIP=1` 而 `exit 0` 不是矛盾：它明说了「有一项没生成」，但没有任何红项。
- `verify.py bootstrap`：它是**生成器**，未生成项 ⇒ `exit 2`，表示「这一步没做完」。
  两者不能互相替代：bootstrap 绿 ≠ 全门禁绿，all 绿 ≠ 派生画像已生成。

## 给 agent 的入口

宿主里说 **`/sdd`** 或「启动工作流」；agent 按 `osw next` 的 brief 干活，用 `osw check` 自证，用 `osw verify` 接受冷验收。支援专家 8 个常驻（`.opencode/agents/`），9 个按需（`archive/`）。

## 更多文档

- 旧版完整文档：[docs/legacy-README.md](docs/legacy-README.md)
- 执行细则：[WORKFLOW.md](WORKFLOW.md) · 角色边界：[AGENTS.md](AGENTS.md) · 术语：[docs/glossary.md](docs/glossary.md)
- 各命令参数：`python3 scripts/osw.py <cmd> --help`
- 目标仓解释器缺 pytest 时：`test` 记 **not_evaluated**（exit 2、附安装命令），
  不会被记成「你的测试没过」；`--python <解释器>` 可指定已装依赖的那个
- 目标仓语义与例外开关：`--repo` / `OSW_REPO` / `--fresh`（verify 兼容别名）/
  `--allow-unreviewed`（仅当**唯一**未评估项是冷评审时允许发布，MANIFEST 记 `reviewed=false`）

## License

MIT（沿用原声明，见 [docs/legacy-README.md](docs/legacy-README.md#license)）。
