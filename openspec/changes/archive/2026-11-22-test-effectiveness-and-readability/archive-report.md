# Archive Report: test-effectiveness-and-readability

## attempt=2
- 拒代理：复杂度≠wc -l；重复率≠rg；安全≠python3 -V；API 文档≠仅 rg 命令名
- lint 证据须 exit=0/py_compile，禁 wc 行数错配
- test-results：通过/失败/跳过须整数；明细类型 test|static-check；仅 test 可 coverage passing
- selftest 新增代理/非数字/static-check 负样本

## Leftovers
- copies SKIP 可能；metrics 耗时=0；专用度量工具未装 ⇒ 合法 N/A
