# A12 干净 worktree + Runtime Bundle Restore 复现报告（Path A）

- 验收类型：只读验收（未修改仓库、未 commit、未 push）
- 冻结 commit：`d7d234eae01a24e96cbe1c67d72bf5898df4a11f`（`d7d234e`）
- 主 worktree：`/Users/amireux/Documents/project/openspec-workflow`
- 干净 worktree：`/tmp/a12-clean-d7d234e`（detached HEAD @ `d7d234e`）
- 执行日期：2026-12-01

---

## 0. 起始状态核对

主仓库 HEAD 即为冻结 commit，无需额外 fallback：

```
$ git rev-parse HEAD
d7d234eae01a24e96cbe1c67d72bf5898df4a11f
$ git status --porcelain   # 空
```

创建干净 worktree（此前不存在，先 `git worktree prune`）：

```
$ git worktree add --detach /tmp/a12-clean-d7d234e d7d234e
Preparing worktree (detached HEAD d7d234e)
HEAD is now at d7d234e fix(runtime): encode codegraph consent in bundle
exit=0
```

---

## 1. 干净性确认（`.flow`/`.decisions`/`.openspec`/`.codegraph` 状态）

```
$ cd /tmp/a12-clean-d7d234e && git rev-parse HEAD
d7d234eae01a24e96cbe1c67d72bf5898df4a11f
$ git status --porcelain        # 空（0 行）
```

restore 前仓库内**无运行时状态目录/文件**：
- `.codegraph/` 仅含被 git 跟踪的占位 `.gitignore`（`*` + `!.gitignore`），无索引数据。
- 无 `.flow/`、无 `.decisions/` 状态数据、无 `.openspec/` 目录（仅 `.openspec-ci.json` 为仓库配置，被跟踪）。
- 无 `openspec/changes/*/.flow`、`*.decisions` 数据目录。

结论：基线为"真正干净"（只有被跟踪的占位/配置）。

---

## 2. Runtime Bundle Restore（`--bootstrap`）

```
$ python3 scripts/runtime_restore.py restore --root . --bootstrap
{
  "version": 1,
  "restored": 106,
  "bootstrapped": true
}
EXIT=0
```

restore 后物化出（均为 gitignore 覆盖，`git status --porcelain` 仍为 0 行）：
- `.codegraph/`：`codegraph.db`(+wal/shm)、`lifecycle.json`、`consent.json`
- `.openspec/`：`project-profile.json`、`architecture-profile.json`、`code-assets.json`
- `.superpowers/`：`progress.md`、`sdd/progress.md`、`sdd/task-brief-template.md`
- 各 change 的 `.flow/`（phase 上下文/bundle 解码），例如归档 change 的 6 个 phase 文件

---

## 3. 单元测试（plain + CI=1）

```
$ python3 -m unittest discover -s tests
Ran 584 tests in 52.887s
OK (skipped=5)
PLAIN_EXIT=0
```

```
$ CI=1 python3 -m unittest discover -s tests
Ran 584 tests in 53.176s
OK (skipped=5)
CI_EXIT=0
```

两轮一致：**584 tests, OK (skipped=5), exit 0**。

---

## 4. 全量校验器（`verify.py all`，带 HMAC key）

```
$ OPENSPEC_REQUIREMENT_HMAC_KEY_FILE="$HOME/.config/openspec-workflow/ra.key" \
  OPENSPEC_DECISION_HMAC_KEY_FILE="$HOME/.config/openspec-workflow/decision.key" \
  python3 scripts/verify.py all
...
PASS=44 FAIL=0 SKIP=2
「OpenSpec 产物齐全」: pass
「业务门禁通过」: pass
VERIFY_ALL_EXIT=0
```

- 44 项全 PASS，0 FAIL，2 SKIP（`scope`、`reuse-first`）。
- 两组均 `pass`（`业务门禁通过`=pass 表示存在活动 change 且业务组已评估通过；非 `NOT EVALUATED`、非退出码 2）。
- 关键项含：`revision` PASS（复算 revision `668283ec7367`，两份用户作用域副本 = 同一 revision）、`copies` PASS（两份副本 sha256 一致）、`skills`/`experts`/`pinned-skills`/`delivery-chain`/`decision` 等均 PASS。
- 118 条 `ADVISORY:` 提示（不阻断，均为 advice 级；见「限制」）。

---

## 5. 归档门禁（`flow_gate.py archived`，带 HMAC key）

```
$ OPENSPEC_REQUIREMENT_HMAC_KEY_FILE=... OPENSPEC_DECISION_HMAC_KEY_FILE=... \
  python3 scripts/flow_gate.py archived \
  --change-dir openspec/changes/archive/2026-12-01-trusted-evidence-and-reuse-precision
PASS: archived
  · requirement-hardening: baseline v3 OK
  · 必需门禁（tier=high，archived）= ['G0', 'G2', 'G3', 'G4', 'G5']
  · 门禁基准: G0: baseline-hash e52b1b837423 与当前产物一致
  · 门禁基准: G2: baseline-hash 8159759b0b6d 与当前产物一致
  · 门禁基准: G3: baseline-hash 73ff5d3726b3 与当前产物一致
  · 门禁基准: G4: N/A 接受（语义审查 ...）
  · 门禁基准: G5: baseline-hash 8fd6d2844f6b 与当前产物一致
  · 归档批准: dec-599aea180ecfdabf 绑定 G5 8fd6d2844f6b
  · 规则包已加载：['core', 'phase-5']
  · 项目知识已刷新（Phase 5）：assets=42
  · 项目知识上下文: Phase 5 已注入（layers=12，CodeGraph hits=20）
FLOW_GATE_EXIT=0
```

关键：**G0/G2/G3/G5 baseline-hash 全部与当前产物一致**（无 drift），G4 合法 N/A（语义审查），归档决定 `dec-599aea180ecfdabf` 经 decision key 绑定到 G5。

---

## 6. 归档产物校验（`verify.py archive`）

```
$ python3 scripts/verify.py archive --change 2026-12-01-trusted-evidence-and-reuse-precision
  ✅ archive: PASS
       G0: baseline-hash e52b1b837423 与归档产物一致
       G2: baseline-hash 8159759b0b6d 与归档产物一致
       G3: baseline-hash 73ff5d3726b3 与归档产物一致
       G4: N/A 接受（语义审查）
       G5: baseline-hash 8fd6d2844f6b 与归档产物一致

PASS=1 FAIL=0 SKIP=0
「OpenSpec 产物齐全」: NOT EVALUATED（0 项适用检查；0 项 SKIP）
「业务门禁通过」: NOT EVALUATED（0 项适用检查；0 项 SKIP）
VERIFY_ARCHIVE_EXIT=0
```

单子命令只产出 1 条检查行（其 PASS ⇒ 退出 0）；其余组 `NOT EVALUATED` 属预期（该子命令不覆盖那些组）。

---

## 7. 6 个 `project-context-phase-*.json` + decision store（带 key）

### 7.1 归档 change 的 6 个 phase 上下文文件

restore 后 `openspec/changes/archive/2026-12-01-trusted-evidence-and-reuse-precision/.flow/` 恰好 6 个文件：

| 文件 | JSON 合法 | phase 字段 | 与 bundle 源比对 |
|------|-----------|-----------|------------------|
| project-context-phase-0.json | ✅ | 0 | DIFFERS（本地重生成，见下） |
| project-context-phase-1.json | ✅ | 1 | IDENTICAL |
| project-context-phase-2.json | ✅ | 2 | IDENTICAL |
| project-context-phase-3.json | ✅ | 3 | IDENTICAL |
| project-context-phase-4.json | ✅ | 4 | IDENTICAL |
| project-context-phase-5.json | ✅ | 5 | DIFFERS（Phase 5 刷新，见下） |

- `.flow/` 由 `.gitignore` 第 23 行 `.flow/` 忽略（`git check-ignore` 命中），属运行时派生，不入库，符合"派生副本"定位。
- bundle 源（tracked）= `openspec/runtime-bundles/files/openspec/changes/archive/2026-12-01-trusted-evidence-and-reuse-precision/__flow__/` 下同名 6 个文件。
- phase-1..4 与 bundle **逐字节一致**。
- phase-0 / phase-5 差异**仅为本地上下文刷新**，非内容丢失：
  - `codegraph query ... -p /private/tmp/a12-clean-d7d234e`（worktree 绝对路径）对比 bundle 里记录的 `-p /Users/.../openspec-workflow`（原始仓库路径）；
  - codegraph hits 的 `updatedAt` 时间戳不同；
  - 由此导致的聚合 `project_profile/architecture_profile/code_assets` 摘要哈希与 `token_estimate`/`bytes` 微小变动。
  - phase-0 在 restore(bootstrap) 时重生成；phase-5 在 `flow_gate archived` 阶段被"项目知识已刷新（Phase 5）"重写。均为预期行为。

### 7.2 Decision store 带 key 校验

```
$ OPENSPEC_DECISION_HMAC_KEY_FILE="$HOME/.config/openspec-workflow/decision.key" \
  python3 scripts/decision_ctl.py verify \
  --change-dir openspec/changes/archive/2026-12-01-trusted-evidence-and-reuse-precision --json
{
  "verified": true,
  "problems": [],
  "store": {
    "root": ".../2026-12-01-trusted-evidence-and-reuse-precision/.decisions",
    "total": 17,
    "by_status": { "INVALIDATED": 1, "APPROVED": 14, "CANCELLED": 2 },
    "key_id": "f2a66b623f8d5daa"
  }
}
DECISION_VERIFY_EXIT=0
```

```
$ OPENSPEC_DECISION_HMAC_KEY_FILE=... python3 scripts/decision_ctl.py selfcheck \
  --change-dir .../2026-12-01-trusted-evidence-and-reuse-precision --json
{ "store_verified": true, "problems": [], "mode": "enforced", "policy_types": 21, ... }
SELFCHECK_EXIT=0
```

```
$ ... python3 scripts/verify.py decision
  ✅ decision: PASS   (decision matrix: 21 types, 6 phases)
PASS=1 FAIL=0 SKIP=0
VERIFY_DECISION_EXIT=0
```

decision store 在带 key 下验签通过（`verified: true`、`problems: []`、`key_id f2a66b623f8d5daa`、17 条决定 14 APPROVED）。

---

## 8. 只读性与最终状态

```
$ cd /tmp/a12-clean-d7d234e && git rev-parse HEAD
d7d234eae01a24e96cbe1c67d72bf5898df4a11f
$ git status --porcelain        # 0 行（所有 restore 产物均被 gitignore）

$ cd /Users/amireux/Documents/project/openspec-workflow && git rev-parse HEAD
d7d234eae01a24e96cbe1c67d72bf5898df4a11f
$ git status --porcelain        # 0 行（主 worktree 未被修改）
```

---

## 结论

**A12 从干净 worktree + runtime bundle restore 复现 Path A —— 复现成立。**

支撑证据（全部 exit 0）：
1. 干净 worktree（仅被跟踪占位，无运行时状态）→ `restore --bootstrap` 退出 0，恢复 106 文件并 bootstrap（含 codegraph 初始化 + `.openspec` profile + `.superpowers`）。
2. `unittest discover`（plain）584 OK / skipped 5；`CI=1` 同结果 → 均 exit 0。
3. `verify.py all` 44 PASS / 0 FAIL / 2 SKIP，两组 `pass`，exit 0；revision 与用户作用域副本一致。
4. `flow_gate.py archived` PASS，G0/G2/G3/G5 baseline-hash 与产物一致，G4 合法 N/A，归档决定 `dec-599aea180ecfdabf` 绑 G5，exit 0。
5. `verify.py archive` PASS（G0/G2/G3/G5 一致、G4 N/A），exit 0。
6. 归档 change 的 6 个 `project-context-phase-{0..5}.json` 存在、JSON 合法、phase 0–5 齐全；1–4 与 bundle 逐字节一致，0/5 为本地上下文刷新（路径/时间戳差异）。
7. decision store 带 key：`decision_ctl verify` `verified:true`、`selfcheck` `store_verified:true`、`verify.py decision` PASS。
8. 干净 worktree 与主 worktree 最终均 `d7d234e`、`git status --porcelain` 为空 → 全程只读，未污染仓库。

---

## 限制与说明

1. **phase-0 / phase-5 上下文与 bundle 非逐字节一致**：因 bootstrap 用 worktree 绝对路径重跑 codegraph 查询并刷新 Phase 5 项目知识，带来 `-p` 路径、`updatedAt` 时间戳与聚合哈希差异。判定为**预期本地派生差异**，不影响门禁基准（G0/G2/G3/G5 baseline 均一致）。若要求"phase 上下文逐字节等同 bundle"，则 phase 0/5 不满足，但该等同并非 Path A 的判定条件。
2. **118 条 `ADVISORY:` 提示**：属 advisory 级（不阻断），多为既有活动 change 的 clarify/requirement-trace 形状建议（如"意图卡风险行缺证据""REQ 未回溯意图""变更面 'infra'/'user-facing' 非法"等）。`verify.py all` 汇总仍为 0 FAIL、两组 pass。这些是历史产物质量问题，非本次复现失败。
3. **`verify.py archive` / `verify.py decision` 的组状态为 `NOT EVALUATED`**：单子命令只产生自身那一段检查行，未覆盖的组显式 `NOT EVALUATED`（不计入通过），符合"分组三态"语义；其自身检查 PASS 故退出 0。
4. 本报告全部命令在干净 worktree 内执行；未对主 worktree 做任何写入。
5. 未执行 scope 收窄与 `implement-spec` 等非默认路径（不在本验收范围）。
