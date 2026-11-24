#!/usr/bin/env bash
# Reconcile CodeGraph impact set with the actual git diff for the Java slice.
# Direction that must hold: every file CodeGraph says is affected was actually touched.
set -euo pipefail

root="$(cd "$(dirname "$0")/.." && pwd)"
project="examples/java-order-service"
ev="${CODEGRAPH_EVIDENCE_DIR:-$root/openspec/changes/archive/2026-11-24-acceptance-gap-closure/evidence/codegraph}"
base="${1:-master}"

for f in impact-applyEvent.txt callers-applyEvent.txt callees-applyEvent.txt explore.txt; do
  [ -s "$ev/$f" ] || { echo "missing evidence: $ev/$f (run scripts/java-codegraph-evidence.sh)" >&2; exit 2; }
done

impact="$(grep -E '^src/[^ ]+\.java$' "$ev/impact-applyEvent.txt" | sort -u)"
if [ -z "$impact" ]; then echo "FAIL: impact set is empty (fail-closed)" >&2; exit 2; fi
if ! printf '%s\n' "$impact" | grep -q 'OrderStatusService.java'; then
  echo "FAIL: impact set lacks OrderStatusService.java (unexpected graph)" >&2; exit 2
fi
diff_files="$(git -C "$root" diff --name-only "$base"...HEAD -- "$project" \
  | sed "s#^$project/##" | sort -u)"

missing="$(comm -23 <(printf '%s\n' "$impact") <(printf '%s\n' "$diff_files"))"
extra="$(comm -13 <(printf '%s\n' "$impact") <(printf '%s\n' "$diff_files"))"
modified_existing="$(git -C "$root" diff --name-only --diff-filter=M "$base"...HEAD -- "$project" \
  | sed "s#^$project/##" | sort -u)"
existing_missing="$(comm -23 <(printf '%s\n' "$modified_existing") <(printf '%s\n' "$impact"))"

echo "impact files:"
printf '  %s\n' $impact
echo "diff files: $(printf '%s\n' "$diff_files" | wc -l | tr -d ' ')"
echo "impact - diff (must be empty):"
printf '  %s\n' ${missing:-<empty>}
echo "diff - impact (new forward dependencies / build files; informational):"
printf '  %s\n' ${extra:-<empty>}

fail=0
if [ -n "$missing" ]; then
  echo "FAIL: CodeGraph reported affected files that are not in the diff: $missing" >&2
  fail=1
fi
if [ -n "$existing_missing" ]; then
  echo "FAIL: pre-existing files were modified but are absent from impact: $existing_missing" >&2
  fail=1
else
  echo "pre-existing modified files absent from impact: <empty>"
fi

check() {
  local file="$1" needle="$2" label="$3"
  if grep -q "$needle" "$ev/$file"; then
    echo "  ok  $label"
  else
    echo "  FAIL $label (missing '$needle' in $file)" >&2
    fail=1
  fi
}

echo "structural assertions:"
check callers-applyEvent.txt "onMessage" "entry consumer calls applyEvent"
check callers-applyEvent.txt "appliesNewerVersion" "nearby test calls applyEvent"
check callees-applyEvent.txt "findForUpdate" "writes: order row lock"
check callees-applyEvent.txt "updateStatus" "writes: order state"
check callees-applyEvent.txt "applied" "writes: audit"
check callees-applyEvent.txt "tryInsert" "writes: idempotency marker"
check explore.txt "OrderStatusService" "entry -> core path present"

if [ "$fail" -ne 0 ]; then
  echo "IMPACT-DIFF CHECK: FAIL"
  exit 1
fi
echo "IMPACT-DIFF CHECK: PASS"
