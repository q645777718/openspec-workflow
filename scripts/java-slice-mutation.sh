#!/usr/bin/env bash
# Targeted mutation for the Java slice: prove the failing tests really depend on the guard.
# usage: bash scripts/java-slice-mutation.sh version-guard|idempotency|idempotency-integration|transaction
set -uo pipefail

variant="${1:-}"
case "$variant" in
  version-guard) test_sel='OrderEventConsumerIntegrationTest#outOfOrderKeepsNewerStatus' ;;
  idempotency)   test_sel='OrderStatusServiceTest#duplicateEventIdIsNotAppliedTwice' ;;
  idempotency-integration) test_sel='OrderEventConsumerIntegrationTest#duplicateDeliveryAppliedOnce' ;;
  transaction)   test_sel='RestartRecoveryTest#rollbackThenRedeliverExactlyOnce' ;;
  *) echo "usage: $0 version-guard|idempotency|idempotency-integration|transaction" >&2; exit 2 ;;
esac

root="$(cd "$(dirname "$0")/.." && pwd)"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

rsync -a --exclude target "$root/examples/java-order-service/" "$work/"

python3 - "$work" "$variant" <<'PY'
import sys
work, variant = sys.argv[1], sys.argv[2]
svc = f"{work}/src/main/java/com/example/orders/service/OrderStatusService.java"
s = open(svc, encoding="utf-8").read()
if variant == "version-guard":
    assert "if (event.version() <= current.version())" in s
    s = s.replace("if (event.version() <= current.version())", "if (false)")
elif variant in ("idempotency", "idempotency-integration"):
    assert "if (processed.exists(event.eventId()))" in s
    s = s.replace("if (processed.exists(event.eventId()))", "if (false)")
    s = s.replace("if (!processed.tryInsert(event.eventId(), event.orderId())) {", "if (false) {")
elif variant == "transaction":
    assert "    @Transactional\n" in s
    s = s.replace("    @Transactional\n", "    // mutated: no @Transactional\n")
else:
    raise SystemExit("unknown variant")
open(svc, "w", encoding="utf-8").write(s)
print(f"mutated {variant}: {svc}")
PY
mut_rc=$?
if [ $mut_rc -ne 0 ]; then echo "MUTATION APPLY FAILED"; exit 2; fi

( cd "$work" && mvn -B -q -Dtest="$test_sel" test ) > "$work/out.log" 2>&1
rc=$?

echo "variant=$variant"
echo "test=$test_sel"
echo "maven_exit=$rc"
tail -n 40 "$work/out.log"

if [ $rc -ne 0 ] && grep -qE "Tests run:.*(Failures: [1-9]|Errors: [1-9])" "$work/out.log"; then
  echo "MUTATION CAUGHT"
  exit 0
fi
if grep -q "No tests were executed" "$work/out.log"; then
  echo "MUTATION INCONCLUSIVE (no tests matched)"
  exit 2
fi
echo "MUTATION NOT CAUGHT"
exit 1
