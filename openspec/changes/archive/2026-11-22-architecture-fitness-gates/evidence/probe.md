# Evidence Probe: architecture-fitness-gates

**说明**: 真实命令；完整 stdout 见 `evidence/architecture/*.txt` 与 `verify-*.txt`；门禁后最终 `all` → change 根 `verify-final.log`。

## T-ARCH

```text
$ python3 scripts/verify.py architecture --change architecture-fitness-gates
# → evidence/architecture/architecture-out.txt（PASS=1）
```

## T-FIT

```text
$ python3 scripts/verify.py architecture-fitness --strict --change architecture-fitness-gates
# 形状+真实性；不得自指充当 QAS
```

## T-FAKE

```text
$ python3 scripts/verify.py selftest
# 须抓住：print 占位；QAS 自指 architecture-fitness
```

## T-WIRE

```text
$ python3 scripts/verify.py commands
# → evidence/architecture/commands-out.txt
```
