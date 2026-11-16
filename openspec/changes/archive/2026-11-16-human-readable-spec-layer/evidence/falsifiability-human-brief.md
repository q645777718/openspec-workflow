# 可证伪证据 · human-brief

## 种红

命令：`python3 scripts/verify.py human-brief`  
操作：暂时清空 `human-brief.md`「一句话问题」正文。  
期望：FAIL（空节）。  
实际：exit=1

```
❌ human-brief: FAIL
       human-brief 模板: OK
       templates/proposal.md 扫读节: OK
       templates/design.md 扫读节: OK
       templates/tasks.md 扫读节: OK
       ERROR: human-readable-spec-layer human-brief「一句话问题」为空或仍是占位
WHY: 格式上人须能基本读懂（非空实质内容）
FIX: 用非占位短句填写「一句话问题」

❌ 0/1 通过，失败：['human-brief']
```

## 恢复

恢复原文后再次运行。  
期望：PASS。  
实际：exit=0

```
✅ human-brief: PASS
       human-brief 模板: OK
       templates/proposal.md 扫读节: OK
       templates/design.md 扫读节: OK
       templates/tasks.md 扫读节: OK
       活动 change human-readable-spec-layer human-brief 形状: OK

✅ 1/1 通过
```
