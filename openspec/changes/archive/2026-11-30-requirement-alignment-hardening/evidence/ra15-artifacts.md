# RA15 链路产物（本次运行整理；脚本输出见 ra15-run.json）

## 需求台账摘要

> 决策记录内部的 `actor` 字段由 broker 统一记为 `human`；真实来源以 `responder=ra-e2e-harness` / `trust=terminal` 为准。

- change: `ra-e2e-demo`
- state: `confirmed`
- baseline: v1 hash `52917eb04c3c7a91` algo `semantic-v2`
- decision: `dec-b33effea9882bd54` confirmed_by `ra-e2e-harness`
- finding_ids: ['F1', 'F2', 'F3', 'F4']
- findings_digest: `2fc013293e097f8f`
- signature: `hmac-sha256` v2 key_id `166928d56b62b3b0`
- hash_full: `52917eb04c3c7a912733ecaac0c6ec947ffeeea1f851b160af4924455dacb273`

## 独立对抗 findings（均已落 store）

| id | severity | blocking | independent | status | closed_by | resolution |
|---|---|---|---|---|---|---|
| F1 | high | False | True | closed |  | acceptance sample AS-3 added |
| F2 | medium | False | True | closed |  | documented as empty output |
| F3 | medium | False | True | closed |  | AS-2 covers repeated spaces |
| F4 | critical | True | True | closed | testing-acceptance-adversary | strip leading/trailing separators |

## 阴性样本：阻塞 finding 未关时基线被拒

```
req_ctl baseline ... -> REJECTED (blocking findings must be closed before baseline)
```

## 设计

```
# Design: RA15 slug chain

## Decision

Use `unicodedata.normalize('NFKD')` + ASCII encode + `re.sub` (stdlib only).

## Alternatives

- third-party `python-slugify`: rejected (constraint: no dependency)
- manual char map: rejected (incomplete, high maintenance)

## Reuse

`src/slug.py` is the single existing entry point; extend it, do not add a layer.
```

## 任务

```
# Tasks

| id | task | status | test |
|---|---|---|---|
| T01 | implement ASCII folding + separator collapse | done | `python3 -m unittest discover -s tests` |
```

## 实现前（RED）

```python
def slugify(text: str) -> str:
    """Turn a title into a URL slug."""
    return text.lower().replace(" ", "-")
```

## 验收样本

```
# Acceptance samples

- AS-1 `Hello, World!` -> `hello-world`
- AS-2 `  A  B ` -> `a-b`
- AS-3 `Crème Brûlée` -> `creme-brulee`
```

## 测试（RED）输出

```
test_collapse_spaces (test_slug.SlugTest.test_collapse_spaces) ... FAIL
test_punctuation (test_slug.SlugTest.test_punctuation) ... FAIL
test_unicode_folds_to_ascii (test_slug.SlugTest.test_unicode_folds_to_ascii) ... FAIL

======================================================================
FAIL: test_collapse_spaces (test_slug.SlugTest.test_collapse_spaces)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private/tmp/ra15-e2e/project/tests/test_slug.py", line 14, in test_collapse_spaces
    self.assertEqual(slugify("  A  B "), "a-b")
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: '--a--b-' != 'a-b'
- --a--b-
+ a-b


======================================================================
FAIL: test_punctuation (test_slug.SlugTest.test_punctuation)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private/tmp/ra15-e2e/project/tests/test_slug.py", line 11, in test_punctuation
    self.assertEqual(slugify("Hello, World!"), "hello-world")
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 'hello,-world!' != 'hello-world'
- hello,-world!
?      -      -
+ hello-world


======================================================================
FAIL: test_unicode_folds_to_ascii (test_slug.SlugTest.test_unicode_folds_to_ascii)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private/tmp/ra15-e2e/project/tests/test_slug.py", line 17, in test_unicode_folds_to_ascii
    self.assertEqual(slugify("Crème Brûlée"), "creme-brulee")
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 'crème-brûlée' != 'creme-brulee'
- crème-brûlée
?   ^     ^ ^
+ creme-brulee
?   ^     ^ ^


----------------------------------------------------------------------
Ran 3 tests in 0.002s

FAILED (failures=3)
```

## 测试（GREEN）输出

```
test_collapse_spaces (test_slug.SlugTest.test_collapse_spaces) ... ok
test_punctuation (test_slug.SlugTest.test_punctuation) ... ok
test_unicode_folds_to_ascii (test_slug.SlugTest.test_unicode_folds_to_ascii) ... ok

----------------------------------------------------------------------
Ran 3 tests in 0.000s

OK
```

## 实现后

```python
import re
import unicodedata


def slugify(text: str) -> str:
    """Fold to ASCII, then collapse every separator to one hyphen."""
    folded = unicodedata.normalize("NFKD", text)
    folded = folded.encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9]+", "-", folded.lower()).strip("-")
```
