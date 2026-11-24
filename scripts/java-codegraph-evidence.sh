#!/usr/bin/env bash
# Regenerate reproducible CodeGraph evidence for the Java slice.
# Pinned by scripts/codegraph.pin (1.6.2); no global install assumption is hidden.
set -euo pipefail

root="$(cd "$(dirname "$0")/.." && pwd)"
project="examples/java-order-service"
out="$root/openspec/changes/archive/2026-11-24-acceptance-gap-closure/evidence/codegraph"
mkdir -p "$out"

expected="$(sed -n 's/^version=//p' "$root/scripts/codegraph.pin")"
actual="$(codegraph --version 2>/dev/null | head -1 | tr -d 'v ')"
if [ "$actual" != "$expected" ]; then
  echo "CodeGraph version mismatch: expected $expected, got $actual" >&2
  exit 2
fi

run() {
  local name="$1"; shift
  {
    echo "\$ $*"
    "$@" 2>&1
  } > "$out/$name.txt"
  echo "wrote $out/$name.txt"
}

cd "$root"
if [ -d "$project/.codegraph" ]; then
  codegraph sync -q "$project" >/dev/null 2>&1 || true
  run status codegraph status "$project"
else
  run init codegraph init "$project" -y
  run status codegraph status "$project"
fi

run explore codegraph explore "order status event consumer" -p "$project"
run callers-applyEvent codegraph callers applyEvent -p "$project"
run callees-applyEvent codegraph callees applyEvent -p "$project"
run impact-applyEvent codegraph impact applyEvent -p "$project"
run impact-class codegraph impact OrderStatusService -p "$project"

printf 'codegraph=%s\nproject=%s\nrevision=%s\n' "$actual" "$project" "$(git rev-parse --short HEAD)" \
  > "$out/env.txt"
echo "done"
