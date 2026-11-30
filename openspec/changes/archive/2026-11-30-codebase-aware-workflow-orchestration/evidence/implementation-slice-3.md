# 实现切片 3：项目知识进入专家上下文

**对应 CB**：CB07、CB08（部分）
**状态**：已实现并测试；CB09 门禁仍未接线。

## 1. 变更

| 文件 | 内容 |
|---|---|
| `scripts/wf/context_governance.py` | 新增 L1/L2 知识源：`project_profile`、`architecture_profile`、`code_assets`、`reuse_analysis`；纳入 ARTIFACT_ONLY 与 FRESH_CONTEXT 白名单；超长截断；仍禁止私有 session/草稿进入评审 |
| `templates/context-governance.json` | 所有角色允许读取上述四类项目知识；forbidden 不变 |
| `tests/test_project_knowledge_context.py` | 3 个样本：ARTIFACT_ONLY 注入、FRESH_CONTEXT 注入、FRESH 仍拒绝 session |

## 2. 实际执行证据

```text
python3 -m unittest tests.test_project_knowledge_context tests.test_context_governance
Ran 17 tests in 1.811s
OK
```

## 3. CB 增量

| CB | 之前 | 现在 | 仍缺 |
|---|---|---|---|
| CB07 六阶段接入 | FAIL | PARTIAL | Phase 0/1/5 的实际注入；CodeGraph 查询仍显式 |
| CB08 专家按需上下文 | FAIL | PARTIAL | 角色内容级差异化（当前是权限级白名单） |

CB09（程序化门禁）仍 **FAIL**：缺少 discovery / index-freshness / reuse-first / architecture-consistency 四类可执行检查与主流程门禁位置。
