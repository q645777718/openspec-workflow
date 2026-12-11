#!/usr/bin/env bash
# Single entry: detached worktree + exported env + closure_final_round.
# Usage: bash scripts/run_closure_final_round.sh
set -euo pipefail

SRC="$(cd "$(dirname "$0")/.." && pwd)"
FIX_TIP="${FIX_TIP:-HEAD}"
WT="${WT:-/tmp/acc-closure-final-round-wt}"
RUN_ID="${RUN_ID:-$(date -u +%Y%m%dT%H%M%SZ)}"

# Fresh detached worktree at FIX_TIP
if [[ -d "$WT" ]]; then
  git -C "$SRC" worktree remove --force "$WT" 2>/dev/null || rm -rf "$WT"
fi
git -C "$SRC" worktree add --detach "$WT" "$FIX_TIP"

# Export for Python os.environ (required)
export REPO="$WT"
export FIX="$WT/openspec/changes/acc-closure-fixture"
export FORMAL="$WT/openspec/changes/acceptance-coverage-closure"
export BUNDLE="$FORMAL/evidence/acceptance-coverage-closure-provenance-fix.bundle"
export RUN_ID
export OUT="/tmp/acc-closure-outer/$RUN_ID"
export PYTHONPATH="$WT/scripts${PYTHONPATH:+:$PYTHONPATH}"
export CLOSURE_FINAL_ROUND=1

mkdir -p "$OUT"

echo "REPO=$REPO"
echo "OUT=$OUT"
echo "HEAD=$(git -C "$REPO" rev-parse HEAD)"

# Pinned CodeGraph on the worktree under test (not author-machine copy alone).
cd "$REPO"
if [[ -x "$SRC/scripts/ensure-codegraph.sh" ]]; then
  bash "$SRC/scripts/ensure-codegraph.sh" || {
    echo "WARN: ensure-codegraph failed; lifecycle will record DEGRADED" >&2
  }
fi
# Prefer init/sync via lifecycle (Python) on $REPO — do not forge consumed flags.
python3 - <<'PY' || true
import os, sys
sys.path.insert(0, os.environ["PYTHONPATH"].split(os.pathsep)[0])
from pathlib import Path
from wf import codegraph_lifecycle as CG
repo = Path(os.environ["REPO"])
r = CG.ensure(repo, repo, auto_init=True, auto_sync=True,
              granted_by="run_closure_final_round")
print("codegraph_ensure", r.get("status"), r.get("reason", ""))
PY

python3 -m wf.closure_final_round
echo "DELIVERY=$OUT/DELIVERY.json"
