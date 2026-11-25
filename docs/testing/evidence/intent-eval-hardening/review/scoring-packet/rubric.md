# 匿名评分 rubric（rubric-v1）

只依据需求文本与匿名输出评分；不要猜测模型、版本或样本来源。
逐项输出 `verdict` ∈ `PASS` / `FAIL` / `NOT EVALUATED`，并给出 `basis`。

## 维度（分项，不给总分）

1. 目标理解
2. 用户/角色识别（若输出未涉及，记 NOT MEASURED）
3. 显式与隐含约束
4. 未决问题与澄清（只问会改变结果的问题）
5. 风险/权限
6. 边界与异常场景
7. 分布式场景推导
8. 需求到测试的追踪

硬失败：权限、安全、迁移、分布式、不可逆风险遗漏不得被其他高分抵消。

## 提交格式

```json
{
  "packet_id": "<packet-manifest.packet_id>",
  "rubric_version": "rubric-v1",
  "scorer": "<scorer-id>",
  "scored_at": "<ISO-8601>",
  "scores": {
    "<anon_id>": {"verdict": "PASS|FAIL|NOT EVALUATED", "basis": "..."}
  }
}
```
