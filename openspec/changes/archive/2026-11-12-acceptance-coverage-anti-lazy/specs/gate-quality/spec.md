---
capability: gate-quality
change: acceptance-coverage-anti-lazy
---

# Delta：gate-quality

## MODIFIED Requirements

### R5 Phase 2 质检核对清单（增列）

在既有 fatal 机械核对项之外，**必须**增列下列项（**不**在本段复制边界类类名）：

**fatal 增列**：

1. **等价类清单与样本映射完备**（依据 `acceptance-coverage-completeness` R1）  
2. **验收对抗攻击清单存在且角色分离**（依据 R2）  
3. **对抗项均已分级且关闭合法**（依据 R3）  
4. **漏测探针活库勾选纪律**（依据 R4）  

**advisory 增列**：

5. **样本密度对照结论已记录**（依据 R5）  
6. **对抗严重度分级质量复核**（依据 R3 advisory）  

既有七项 fatal 机械核对保持不变；本 delta 使 Phase 2 fatal 机械项在完备度维度上扩展。

## Acceptance Criteria

- **AC-R5-cov**：规则文档与执行文档 Phase 2 清单可见上述增列关键词；未复制边界类类名。

## Validation Matrix

| 验证项 ID | 验证项 | 验证方式 | 通过判据 | 阶段/角色 | 分级 |
|-----------|--------|----------|----------|-----------|------|
| V2-R5-cov-1 | 完备度增列已接线 | 检索 | AGENTS/WORKFLOW Phase 2 含四 fatal 关键词 | Phase 2 | fatal |

### 双向样本

- **G-V2-R5-cov-1**：四处关键词均存在 → 通过  
- **B-V2-R5-cov-1**：缺「漏测探针活库勾选纪律」→ 不通过  

**既有缺口登记**：未改动的既有验证项不追溯；触发条件 = 其下次被修改。

## Definition of Done

- [ ] V2-R5-cov-1 通过  
- [ ] 全部 fatal 验证项通过  
- [ ] advisory 验证项已记录结论（本 delta 无强制新增 advisory 记录项于本文件）  
- [ ] 全部改动限于本 change 交付范围  
- [ ] 运行时副本同步条以 `acceptance-coverage-completeness` DoD 引用覆盖  
