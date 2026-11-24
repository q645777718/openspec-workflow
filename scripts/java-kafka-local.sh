#!/usr/bin/env bash
# Local Java/Kafka test entry point (embedded Kafka; no Docker required).
set -euo pipefail

root="$(cd "$(dirname "$0")/.." && pwd)"
cd "$root/examples/java-order-service"

echo "=== ENV ==="
java -version 2>&1 | head -2
mvn -v 2>&1 | head -3

echo "=== TEST ==="
mvn -B -q test

echo "=== SUREFIRE ==="
grep -h "Tests run:" target/surefire-reports/*.txt

echo "=== BOUNDARIES ==="
echo "Covered: duplicate delivery, out-of-order, two consumer instances, rebalance continuation,"
echo "malformed event, Spring-context restart, rollback/redelivery."
echo "NOT EVALUATED here: separate-JVM crash recovery, network partition/proxy faults, DLQ."
echo "See docs/testing/java-kafka-local.md for prerequisites and the exact test matrix."
