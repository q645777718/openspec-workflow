# Acceptance Samples: acceptance-coverage-closure

## positive

| ID | 映射 | 输入 | 期望 |
|----|------|------|------|
| G-S1 | V-R1-1 | 三条标准两条证据 | overall=not_evaluated；C blocker；A/B pass |
| G-S2 | V-R2-1 | 补跑 CLI+断言 | 该项 pass |
| G-S5 | V-R4-1 | 两次 check | 仅一张 ACC-REVERIFY-C |
| G-S7 | V-R3-1 | flow_gate accept-coverage | 缺项阻断；补齐后 pass |

## negative

| ID | 映射 | 输入 | 期望 |
|----|------|------|------|
| B-S1 | V-R1-1 | 伪造删掉第三行仍全过 | 拒绝（分母=台账） |
| B-S2 | V-R2-1 | 仅 library 证据 | not_evaluated |
| B-S3 | V-R2-2 | 仅 rc≠0 | not_evaluated（非负例 pass） |
| B-S4 | V-R2-3 | fragmented=true | not_evaluated |
