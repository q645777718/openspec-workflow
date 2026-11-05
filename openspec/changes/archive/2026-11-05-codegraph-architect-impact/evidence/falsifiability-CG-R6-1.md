# 可证伪: CG-R6-1

## 种红

将 `scripts/codegraph.pin` 的 `version` 改为 `latest`。

```text
$ bash scripts/ensure-codegraph.sh --check
ERROR: refusing version=latest; pin a semver
# → RED_OK_pin（非零退出）
```

## 回滚

恢复 `version=1.6.2`。

```text
$ bash scripts/ensure-codegraph.sh --check
PASS: codegraph 1.6.2 on PATH
# → GREEN_PIN_OK
```
