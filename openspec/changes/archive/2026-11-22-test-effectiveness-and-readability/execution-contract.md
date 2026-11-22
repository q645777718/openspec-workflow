# 执行契约：test-effectiveness-and-readability

**Change**: `test-effectiveness-and-readability`
**attempt**: 2

## Tickets（串行 · blocking edges）

### T00 — 模板

- **Title**: 模板扩展
- **What it delivers**: test-strategy §5；evidence/test-results；evidence/quality-metrics；coverage 纪律；review 质量度量节
- **执行者**: engineering-backend-architect
- **Blocked by**: —
- **Status**: done
- **attempt**: 1
- **implementation notes**: 已落 templates/
- **Acceptance criteria**:
  - [x] 四类模板变更存在
- **落地文件集**:
  - `templates/test-strategy.md`
  - `templates/evidence/test-results.md`
  - `templates/evidence/quality-metrics.md`
  - `templates/coverage-matrix.md`
  - `templates/review-report.md`

### T01 — test-evidence 检查

- **Title**: test-evidence 校验器
- **What it delivers**: check_test_evidence；ADVISORY_CHECKS；selftest 负样本
- **执行者**: engineering-backend-architect
- **Blocked by**: T00
- **Status**: done
- **attempt**: 1
- **implementation notes**: scripts/verify.py
- **Acceptance criteria**:
  - [x] 子命令可运行；strict 负样本抓住
- **落地文件集**:
  - `scripts/verify.py`

### T02 — quality-metrics 检查

- **Title**: quality-metrics 校验器
- **What it delivers**: check_quality_metrics；固定五行
- **执行者**: engineering-backend-architect
- **Blocked by**: T01
- **Status**: done
- **attempt**: 1
- **implementation notes**: scripts/verify.py
- **Acceptance criteria**:
  - [x] 缺 lint 行 strict FAIL
- **落地文件集**:
  - `scripts/verify.py`

### T03 — 接线

- **Title**: 规则/配置接线
- **What it delivers**: AGENTS advisory 8 类；WORKFLOW 命令表与 Phase 3/4 检查项；config 注释
- **执行者**: engineering-backend-architect
- **Blocked by**: T02
- **Status**: done
- **attempt**: 1
- **implementation notes**: —
- **Acceptance criteria**:
  - [x] commands 差集空
- **落地文件集**:
  - `AGENTS.md`
  - `WORKFLOW.md`
  - `openspec/config.yaml`

### T04 — 强化 coverage / refactor-log

- **Title**: 占位拒绝与空泛收口 ADVISORY
- **What it delivers**: passing 禁（示例）；refactor 空泛 ADVISORY
- **执行者**: engineering-backend-architect
- **Blocked by**: T03
- **Status**: done
- **attempt**: 1
- **implementation notes**: —
- **Acceptance criteria**:
  - [x] selftest passing 占位 → coverage FAIL
- **落地文件集**:
  - `scripts/verify.py`

### T05 — 证据与自证

- **Title**: 活动 change 证据 + selftest 收口
- **What it delivers**: evidence/quality/*；verify-selftest；coverage-matrix；test-results；quality-metrics
- **执行者**: engineering-backend-architect
- **Blocked by**: T04
- **Status**: done
- **attempt**: 1
- **implementation notes**: —
- **Acceptance criteria**:
  - [x] selftest 绿；本 change --strict 相关检查 PASS
- **落地文件集**:
  - `openspec/changes/test-effectiveness-and-readability/evidence/**`
  - `openspec/changes/test-effectiveness-and-readability/architecture-fitness.md`
