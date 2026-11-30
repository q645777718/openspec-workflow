# 独立验收发现 → 修复记录

独立评审（同机新上下文，isolation=degraded）发现并已修复：

| 发现 | 修复 | 验证 |
|---|---|---|
| `test-strategy.md` 为 41 字节占位，导致全量测试 `test_evidence_strict` 失败 | 重写为完整测试策略（§4 非功能范围、§4′ 七信号、§4″ 反向验证、§4‴ distributed） | `unittest discover` → 364 tests OK (5 skipped) |
| `targetctl profile` 永远 PARTIAL：architecture 无 `status` | `architecture_profiler.profile()` 增加 `status: "OK"` | `examples/java-order-service` → `OK: profile`，architecture=ddd 1.0，assets=7 |
| Javadoc 中的 "Kafka" 被当成违规依赖 | 新增 `_strip_noise()`，扫描前去掉注释与字符串 | 8/8 discovery/architecture 测试 OK |
| CB14 行仍写 NOT_EVALUATED，与统计矛盾 | 修正 CB14 行为 PARTIAL；统一三处统计为 0 PASS / 14 PARTIAL / 1 NE | 人工核对三处文本一致 |

修复后全量状态：

```text
python3 -m unittest discover -s tests -p 'test_*.py'
Ran 364 tests in 29.875s
OK (skipped=5)

python3 scripts/verify.py all
PASS=34 FAIL=6 SKIP=4
```

剩余 FAIL：`specs`/`architecture`/`constituent-depth`/`business-landing`/`completion`（本 change 的 Phase 1/2 产物未产出）+ 存量 `unified-human-decision-orchestration` G3 漂移（与本 change 无关）。
