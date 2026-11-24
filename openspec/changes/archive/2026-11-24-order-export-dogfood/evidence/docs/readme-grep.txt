COMMAND: rg -n 'ambiguity-scan|selection-order|fault-derivation|implement-trace' README.md
17:- 新增子命令：`ambiguity-scan` / `selection-order` / `fault-derivation` / `implement-trace`
294:python3 scripts/verify.py ambiguity-scan       # 歧义扫描 / 示例映射 / 问题召回双统计（advisory）
295:python3 scripts/verify.py selection-order      # 选型顺序四步闸：约束→本地→外查→实验（advisory）
296:python3 scripts/verify.py fault-derivation     # 七信号故障推导 + 反向验证（advisory）
297:python3 scripts/verify.py implement-trace      # 实现票三动作：改前读路径 / 改中真实入口 / 改后可用可读（advisory）
