# PRD 输入（模式 B）

痛点：已有 CodeGraph，但缺少「业务是否实现闭环」的检测。模块可并存而无调用边（如审核 ‖ 推送）。

目标：在 openspec-workflow 增加 `business-closed-loop-check`，跨 seam 闭环门闩强制 hop 证据表；`verify.py closed-loop` 卡形状。

参考：open-gsd gsd-integration-checker 心智；证据用 CodeGraph。
