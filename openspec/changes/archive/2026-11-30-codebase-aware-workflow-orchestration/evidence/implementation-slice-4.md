# 实现切片 4：四类程序化检查 + 运行时副本降级声明

**对应 CB**：CB09（部分）
**状态**：检查已实现并可拒绝无效证据；尚未接入强制阶段门禁，故 CB09 仍为 PARTIAL。

## 1. 变更

| 文件 | 内容 |
|---|---|
| `scripts/verify.py` | 新增四个子命令：`project-discovery`、`index-freshness`、`reuse-first`、`architecture-consistency`。存在但无效（伪造/过期/缺证据/违规依赖）⇒ FAIL；缺失 ⇒ SKIP（不冒充已执行） |
| `WORKFLOW.md` | 命令表新增四行（判据可达性入口 ①） |
| `tests/test_project_discovery.py` / `tests/test_code_assets.py` | 覆盖画像新鲜度、架构误导目录、复用检索门槛等正反样本 |

## 2. 实际执行

```text
python3 scripts/verify.py commands        # PASS
python3 scripts/verify.py reuse-first     # SKIP（本仓未生成复用分析）
python3 scripts/verify.py project-discovery  # SKIP（本仓无 .openspec/project-profile.json）
python3 scripts/verify.py all             # PASS=33 FAIL=7 SKIP=4
```

## 3. 新增失败：运行时副本 revision（显式降级）

编辑 `WORKFLOW.md`（规则层）后，用户作用域的运行时副本仍为旧 `revision`：

```text
/Users/mjl/.zcode/skills/openspec-sdd/SKILL.md → bac0f33631d5
/Users/mjl/.cursor/skills/sdd/SKILL.md → bac0f33631d5
复算 revision = 23e939aa332a
```

按 AGENTS.md「运行时副本是派生副本（防再漂移）」：用户作用域改动需**显式授权**；
未授权时降级为 advisory，但**必须显式声明**：

> **本变更在运行时（已安装的 /sdd 技能）尚未生效（死文档状态）**；
> 需用户授权后同步 `~/.zcode/skills/openspec-sdd/SKILL.md` 与 `~/.cursor/skills/sdd/SKILL.md`
> 的派生标记与正文，并复算 revision。

该条作为遗留风险移交归档阶段，不伪造同步。

## 4. CB09 还缺

- 四类检查尚未作为 `flow_gate` 的强制门禁（当前是命令级可复跑检查）。
- 缺正/反向样本在“真实主流程入口”被拒绝的证据（CB09 的不可绕过要求）。
