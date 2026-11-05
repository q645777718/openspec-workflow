# Archive Report: command-style-dynamic-dispatch

**Date**: 2026-11-05  
**Status**: archived  
**G5**: pass  

## Summary

规则层落地 Command 式动态派发：派发表、下一跳 Command、`verify dispatch`、ADR-0005、词汇表、编排者边界、书面场景与可证伪证据；运行时 skill 副本 revision=`bac61e64108c` 已更新。

## Artifacts archived

- proposal / design / specs / AS / scenarios / contract / qc / review / evidence / workpad / research

## Shared specs

- 已同步 `openspec/specs/command-style-dispatch/spec.md`

## Runtime copies

- zcode + Cursor sdd/openspec-workflow skill：探测句 + revision 已更新  
- Cursor `~/.cursor/openspec-workflow/` 规则镜像已同步关键文件  

## Leftover risks

- `copies` 子命令因 invariants 仅登记 1 路径而 SKIP（双副本逐字节未强制）  
- isolation=degraded 贯穿 QC/Review  

## Non-Goals respected

未引入图运行时；未放宽并行/WIP=1；未改阶段主责表。
