# 可证伪证据 ADC-R8-2

探测句：`testing-integration` 于三处 `agents/testing-integration.md`

## 基线
```
/Users/mjl/Documents/project/openspec-workflow-work/openspec-workflow-master/agents/testing-integration.md: HIT
/Users/mjl/.cursor/openspec-workflow/agents/testing-integration.md: HIT
/Users/mjl/.zcode/workspace/default/openspec-workflow/agents/testing-integration.md: HIT
```

## 种红
动作：暂时移走 Cursor 副本该文件
```
/Users/mjl/Documents/project/openspec-workflow-work/openspec-workflow-master/agents/testing-integration.md: HIT
/Users/mjl/.cursor/openspec-workflow/agents/testing-integration.md: MISS
/Users/mjl/.zcode/workspace/default/openspec-workflow/agents/testing-integration.md: HIT
(三处不一致 — RED)
```

## 回滚
```
/Users/mjl/Documents/project/openspec-workflow-work/openspec-workflow-master/agents/testing-integration.md: HIT
/Users/mjl/.cursor/openspec-workflow/agents/testing-integration.md: HIT
/Users/mjl/.zcode/workspace/default/openspec-workflow/agents/testing-integration.md: HIT
```

**结论**：故意不同步使 L3 失败，回滚后三处 HIT。绑定 AS-id = ADC-R8-2。
