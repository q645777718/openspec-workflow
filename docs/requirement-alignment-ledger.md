# 需求台账 CLI（requirement-alignment hardening）

**适用范围**：`.openspec.yaml` 声明 `requirement_hardening: true` 的 change。

**状态源**：唯一台账是 `<change>/.flow/requirements.json`；本文只说明操作，不定义第二状态。

## 1. 访谈与需求

```bash
python3 scripts/req_ctl.py init    --change-dir <change>
python3 scripts/req_ctl.py context --change-dir <change> --target <repo>
python3 scripts/req_ctl.py ask     --change-dir <change> --class A|B|C|D --text "..." [--evidence ...] [--answer ...]
python3 scripts/req_ctl.py answer  --change-dir <change> --id Q1 --answer "..." [--source user_answer]
python3 scripts/req_ctl.py assume  --change-dir <change> --text "..." --verification "..."
python3 scripts/req_ctl.py require --change-dir <change> --kind goal|solution|constraint|fact \
                                   --text "..." --source user_input [--evidence ...]
```

- `A` 类问题必须先有工程证据；`B` 类由专家决定并把答案记入台账；`C/D` 未答会阻塞基线。
- `kind` 区分业务目标 / 技术方案 / 约束 / 事实；基线至少要有 1 条 `goal`。
- `context` 写入项目画像、架构、资产与 CodeGraph 证据；基线门禁要求 `project_context.fingerprint` 非空。

## 2. 独立对抗（findings 必须落 store）

```bash
python3 scripts/req_ctl.py review --change-dir <change> --role testing-acceptance-adversary \
                                  --independent --scope "requirement baseline"
python3 scripts/req_ctl.py findings-import --change-dir <change> --file findings.json
python3 scripts/req_ctl.py close  --change-dir <change> --id F1 --resolution "..."
```

`findings.json` 是数组（或 `{"findings": [...]}`），每项字段：

| 字段 | 必填 | 说明 |
|------|------|------|
| `text` | 是 | finding 内容（按规范化文本去重） |
| `id` | 否 | 缺省按 `F<n>` 编号 |
| `severity` | 否 | `low` / `medium` / `high` / `critical` |
| `blocking` | 否 | **缺省 true**；阻塞项未关闭时不得建基线 |
| `role` | 是（独立 review 时） | 产出角色 |
| `independent` | 否 | 是否独立上下文 |
| `review_id` | 否 | 必须指向已登记的 review（`RV<n>`） |
| `resolution` / `status` | 否 | 有关闭意图时导入即关闭；**blocking 还必须给 `closed_by`** |

基线哈希（`semantic-v2`）覆盖 `requirements / assumptions / questions / adversarial / reviews`；
基线 payload 记录 `finding_ids`、`review_ids`、`findings_digest`。修改任一 finding 都会触发哈希漂移。
重复导入同一文本时不会静默丢弃更强的字段：`blocking` 取 OR、`severity` 取更高值。

## 3. 基线签名（外部密钥）

```bash
# 一次性生成（仓库外、0600）
python3 scripts/req_ctl.py keygen --out ~/.config/openspec-workflow/ra.key

export OPENSPEC_REQUIREMENT_HMAC_KEY_FILE=~/.config/openspec-workflow/ra.key
# 或复用决策库密钥：OPENSPEC_DECISION_HMAC_KEY_FILE

python3 scripts/req_ctl.py baseline --change-dir <change> \
        --decision <dec-id> --confirmed-by user --require-independent
python3 scripts/req_ctl.py status   --change-dir <change> \
        --require-signature --require-independent
```

- 密钥只在仓库外；`req_ctl` 不把密钥写入 change 目录。
- 签名是 `HMAC-SHA256(change_id + version + decision_id + full SHA-256 digest)`，并记录 `key_id`；
  `status` 返回 `valid / unsigned / unverifiable / tampered`。短哈希只用于展示，校验同时比对完整摘要。
- **失败关闭**：`flow_gate` 与 `python3 scripts/verify.py requirement-ledger` 对 opt-in change 要求
  **签名有效 + 至少一次独立 review + 每条 finding 有 role 且 `review_id` 指向独立 review、role 一致**；
  无密钥或未签名 ⇒ 不得判 `pass`。
- **回滚检测**：门禁会自校验决策库（事件链/截断锚点），并要求基线决策是**事件日志中最后一次**
  已批准的 `requirement_scope` 决策；把 store 回滚到旧基线（连同旧决策）会被判「疑似回滚」。
- 攻击者若只改 store 并重算明文哈希，签名无法跟随 ⇒ `status` 判 `tampered`。
- 残余边界：能读仓库外密钥的主机级攻击者不在本机制防护范围内；生产密钥应由用户持有。

## 4. 变更失效

```bash
python3 scripts/req_ctl.py invalidate --change-dir <change> --reason "..."
```

基线后任何 store 变更由 `save()` 自动失效：`baseline.status=invalidated`、`state=invalidated`，
必须重新确认并写入新的基准哈希后才能继续下游。

## 5. 全链 E2E（RA15）

```bash
python3 scripts/e2e/ra_full_chain.py --workdir /tmp/ra15 --json
```

在临时项目上跑通：访谈 → 独立 review/findings → 签名基线 → 设计 → 红→绿测试 → 知识刷新 →
`_requirement_gate` PASS，并在最后做一次“重算明文哈希”的篡改负样本。

> 该链的确认环节使用 harness 的 `terminal` trust 决策；真实宿主原生批准的证据归 R9（RA09）。
