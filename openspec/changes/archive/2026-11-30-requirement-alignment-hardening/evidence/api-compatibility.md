# API Compatibility

- 新增 `req_ctl.py` CLI 与 `verify.py requirement-ledger`；旧命令/退出码不变。
- 新 `.flow/requirements.json` 为内部产物；旧 change 无该文件时 SKIP。
- `requirement_hardening: true` 为 opt-in，未开启的 change 行为不变。
