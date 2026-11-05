#!/usr/bin/env bash
# Ensure pinned CodeGraph CLI is available. Does not vendor engine source.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PIN_FILE="${ROOT}/scripts/codegraph.pin"

die() { echo "ERROR: $*" >&2; exit 1; }

read_pin() {
  local key="$1"
  awk -F= -v k="$key" '$1==k {print $2; exit}' "$PIN_FILE"
}

[[ -f "$PIN_FILE" ]] || die "missing pin file: scripts/codegraph.pin"

PKG="$(read_pin package)"
VER="$(read_pin version)"
[[ -n "$PKG" && -n "$VER" ]] || die "pin file must set package= and version="
[[ "$VER" != "latest" ]] || die "refusing version=latest; pin a semver"

SPEC="${PKG}@${VER}"

check_only=false
if [[ "${1:-}" == "--check" ]]; then
  check_only=true
fi

have_ver=""
if command -v codegraph >/dev/null 2>&1; then
  have_ver="$(codegraph version 2>/dev/null | head -1 | tr -d '[:space:]' || true)"
fi

if $check_only; then
  [[ -n "$have_ver" ]] || die "codegraph not on PATH (run: scripts/ensure-codegraph.sh)"
  # version output may be plain semver or contain it
  echo "$have_ver" | grep -q "$VER" || die "codegraph on PATH is '$have_ver', expected $VER (re-run ensure without --check)"
  echo "PASS: codegraph $VER on PATH"
  exit 0
fi

if [[ -n "$have_ver" ]] && echo "$have_ver" | grep -q "$VER"; then
  echo "OK: already have codegraph $VER"
  exit 0
fi

command -v npm >/dev/null 2>&1 || die "npm required to install $SPEC"
echo "Installing $SPEC (global)…"
npm install -g "$SPEC"
command -v codegraph >/dev/null 2>&1 || die "install finished but codegraph not on PATH; open a new shell"
echo "OK: $(codegraph version 2>/dev/null | head -1)"
