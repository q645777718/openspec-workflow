# API Compatibility

- 新增 CLI：`targetctl profile`、`flow_gate phase` 内部上下文产物；未移除旧参数。
- 新 `--no-codegraph-consent` / `--force` 为可选；默认行为向后兼容（无 target 时 SKIP/NOTE）。
- verify 新增四个子命令；旧子命令与退出码语义不变。
