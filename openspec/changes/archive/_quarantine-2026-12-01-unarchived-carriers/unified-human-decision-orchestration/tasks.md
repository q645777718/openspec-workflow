# Tasks: unified-human-decision-orchestration

| ID | 任务 | Owner | 依赖 | 状态 |
|----|------|-------|------|------|
| T01 | 决策模型 / 策略矩阵 / 状态机 / 证据存储 | engineering-software-architect | — | review |
| T02 | Broker / SPI / 适配器注册 / 能力探测 | engineering-software-architect | T01 | review |
| T03 | 门禁 + 控制器 / 专家入口 / 恢复 / 运行时接线 | engineering-backend-architect | T02 | review |
| T04 | CLI 与校验器接线 | engineering-backend-architect | T03 | review |
| T05 | 单元 / 集成 / 负向 / 回归证据 | testing-integration | T01–T04 | review |

## 完成证据

- T01: `python3 -m unittest tests.test_unified_decision`（37 tests）
- T02: 同上（Probe/Registry 类）
- T03: `python3 -m unittest tests.test_decision_wiring`（5 tests）
- T04: `python3 scripts/verify.py decision` / `python3 scripts/verify.py commands`
- T05: `python3 -m unittest discover -s tests -p 'test_*.py'`（340 tests，OK）
