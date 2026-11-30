"""Shared test helper: give a copied demo change a trusted legacy registration.

Fixtures in ``docs/testing/evidence`` simulate pre-policy historical changes.
They used to self-declare ``capability_profile: legacy``. That shortcut is now
rejected by design, so tests create a repo-shaped temp dir and register the
exact fixture name/capability subset with a controller key. This keeps the
security property ("a change cannot authorize itself") while preserving the
fixture semantics.
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from wf import capabilities as CAP  # noqa: E402

FIXTURE_CAPS = ["requirement_hardening", "codebase_aware", "decision_gate"]


def register_legacy_fixture(repo: Path | str, name: str) -> None:
    repo = Path(repo).resolve()
    adr = repo / "docs" / "adr" / "0001-fixture.md"
    adr.parent.mkdir(parents=True, exist_ok=True)
    if not adr.exists():
        adr.write_text("test fixture source\n", encoding="utf-8")
    (repo / "openspec" / "changes" / name).mkdir(parents=True, exist_ok=True)
    CAP.register_legacy(repo, change=name, source="docs/adr/0001-fixture.md",
                        caps=FIXTURE_CAPS,
                        reason="test fixture simulating a pre-policy change",
                        approved_by="repo-maintainer:test-fixtures")


def make_legacy_change(tmp: Path | str, demo: Path | str, name: str = "change") -> Path:
    repo = Path(tmp) / "repo"
    change = repo / "openspec" / "changes" / name
    change.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(demo, change)
    register_legacy_fixture(repo, name)
    return change
