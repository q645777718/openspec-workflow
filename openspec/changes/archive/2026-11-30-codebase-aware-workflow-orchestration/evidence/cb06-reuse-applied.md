# CB06 生成后复用核对（PASS）

- `code_assets.verify_applied(analysis, candidate_text)`：
  - REUSE/EXTEND/REFACTOR：候选代码必须引用至少一个候选符号/文件名，否则失败；
  - NEW：必须有理由且 ≥2 次实际检索。
- `workflow_ctl._finalize()` 在应用候选后、跑测试前调用；失败直接 `Rejected`。
- 测试：`tests/test_code_assets.py::test_verify_applied_reuse`（引用通过、未引用失败）。
