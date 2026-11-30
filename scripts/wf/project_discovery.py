"""Project discovery: build a project profile from real files, not dir names.

The profile is evidence-first: every claim carries a path, a marker count and a
content hash where applicable. Unsupported languages are listed explicitly; the
engine never invents coverage.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import time
from collections import Counter
from pathlib import Path

from . import codegraph_lifecycle as CG

EXCLUDE_DIRS = {
    ".git", ".codegraph", ".openspec", "node_modules", "target", "dist", "build",
    "__pycache__", ".idea", ".mypy_cache", ".pytest_cache", "coverage",
}
LANG_EXT = {
    ".java": "Java", ".kt": "Kotlin", ".py": "Python", ".js": "JavaScript",
    ".jsx": "JavaScript", ".ts": "TypeScript", ".tsx": "TypeScript", ".go": "Go",
    ".rs": "Rust", ".cs": "C#", ".rb": "Ruby", ".php": "PHP", ".vue": "Vue",
    ".sql": "SQL", ".yaml": "YAML", ".yml": "YAML", ".json": "JSON",
}
BUILD_FILES = {
    "pom.xml": ("maven", "xml"),
    "build.gradle": ("gradle", "text"),
    "build.gradle.kts": ("gradle-kts", "text"),
    "settings.gradle": ("gradle", "text"),
    "settings.gradle.kts": ("gradle-kts", "text"),
    "package.json": ("npm", "json"),
    "pyproject.toml": ("python", "text"),
    "requirements.txt": ("python", "text"),
    "go.mod": ("go", "text"),
    "Cargo.toml": ("cargo", "text"),
}
TEST_HINTS = ("src/test", "tests/", "/test/", "__tests__", "spec/")
ENTRY_PATTERNS = (
    ("java-main", re.compile(r"public\s+static\s+void\s+main\s*\(")),
    ("spring-boot", re.compile(r"@SpringBootApplication")),
    ("python-main", re.compile(r"if\s+__name__\s*==\s*['\"]__main__['\"]")),
    ("node-main", re.compile(r"\"main\"\s*:")),
    ("go-main", re.compile(r"func\s+main\s*\(")),
)
INFRA_HINTS = {
    "kafka": ("kafka",), "rabbitmq": ("rabbit",), "redis": ("redis",),
    "mysql": ("mysql",), "postgres": ("postgres",), "mongo": ("mongo",),
    "elasticsearch": ("elasticsearch",), "nacos": ("nacos",),
    "docker": ("dockerfile", "docker-compose"), "kubernetes": ("k8s", "kustomization"),
}
DOC_HINTS = ("CONTEXT.md", "AGENTS.md", "README.md", ".editorconfig",
             "checkstyle.xml", ".eslintrc", "ruff.toml", "pyproject.toml")
MAX_SCAN = 5000
MAX_READ = 512 * 1024


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8", "replace")).hexdigest()[:16]


def _walk(target: Path):
    out = []
    for base, dirs, files in os.walk(target):
        dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
        for name in files:
            out.append(Path(base) / name)
            if len(out) > 200000:
                return out
    return out


def _read(path: Path, limit: int = MAX_READ) -> str:
    try:
        data = path.read_bytes()[:limit]
        return data.decode("utf-8", "replace")
    except OSError:
        return ""


def _modules(target: Path, files: list[Path], build_kind: str) -> dict:
    mods = []
    for path in files:
        name = path.name
        if name in ("pom.xml", "build.gradle", "build.gradle.kts", "package.json"):
            rel = path.relative_to(target).as_posix()
            if rel in ("pom.xml", "build.gradle", "build.gradle.kts", "package.json"):
                continue
            mods.append({"path": rel, "dir": str(Path(rel).parent), "kind": name})
    # Maven <module> children
    root_pom = target / "pom.xml"
    if root_pom.is_file():
        text = _read(root_pom)
        for m in re.finditer(r"<module>\s*([^<\s]+)\s*</module>", text):
            mods.append({"path": f"{m.group(1)}/pom.xml", "dir": m.group(1), "kind": "maven-module"})
    gradle = target / "settings.gradle"
    if gradle.is_file():
        text = _read(gradle)
        for m in re.finditer(r"include\s*\(?\s*['\"]([^'\"]+)['\"]", text):
            mods.append({"path": m.group(1), "dir": m.group(1), "kind": "gradle-module"})
    dedup = {m["dir"]: m for m in mods}
    return {"count": len(dedup), "items": sorted(dedup.values(), key=lambda x: x["dir"])}


def discover(target: Path | str, root: Path | str, *, max_scan: int = MAX_SCAN) -> dict:
    target = Path(target).resolve()
    files = _walk(target)
    langs = Counter()
    tests = []
    entries = []
    evidence = []
    scanned = 0
    for path in files:
        ext = path.suffix.lower()
        if ext in LANG_EXT:
            langs[LANG_EXT[ext]] += 1
        rel = path.relative_to(target).as_posix()
        if any(h in rel for h in TEST_HINTS) and ext in (".java", ".kt", ".py", ".js", ".ts", ".tsx", ".go"):
            tests.append(rel)
        if scanned >= max_scan:
            continue
        if ext not in (".java", ".kt", ".py", ".js", ".ts", ".go"):
            continue
        text = _read(path, 64 * 1024)
        scanned += 1
        for kind, pat in ENTRY_PATTERNS:
            if pat.search(text):
                entries.append({"kind": kind, "path": rel})
                break

    build_items = []
    infra = Counter()
    for name, (kind, _) in BUILD_FILES.items():
        path = target / name
        if path.is_file():
            text = _read(path)
            build_items.append({"file": name, "kind": kind, "sha256": _sha(text)})
            evidence.append({"claim": "build", "file": name, "sha256": _sha(text)})
            low = text.lower()
            for tech, needles in INFRA_HINTS.items():
                if any(n in low for n in needles):
                    infra[tech] += 1
    for path in files:
        low = path.name.lower()
        for tech, needles in INFRA_HINTS.items():
            if any(n in low for n in needles):
                infra[tech] += 1

    conventions = [name for name in DOC_HINTS if (target / name).exists()]
    configs = [p.relative_to(target).as_posix() for p in files
               if p.name in ("application.yml", "application.yaml", "application.properties",
                             "Dockerfile", "docker-compose.yml", "docker-compose.yaml",
                             ".env.example", "kustomization.yaml")][:50]
    tests_meta = {
        "count": len(tests),
        "samples": sorted(tests)[:20],
        "frameworks": sorted({f for f, needles in {
            "junit": ("junit", "org.junit"), "pytest": ("pytest", "unittest"),
            "jest": ("jest", "vitest"), "go-test": ("testing",)}.items()
            if any(n.lower() in " ".join(tests).lower() for n in needles)}),
    }
    supported = sorted(langs)
    unsupported = sorted({LANG_EXT[p.suffix.lower()] for p in files
                          if p.suffix.lower() in LANG_EXT} - set(supported))
    profile = {
        "version": 1,
        "kind": "project-profile",
        "target": str(target),
        "generated_at": _now(),
        "git": CG._git(target),
        "fingerprint": CG.fingerprint(target, root)["sha256"],
        "languages": dict(langs.most_common()),
        "build": {"items": build_items, "kinds": sorted({b["kind"] for b in build_items})},
        "modules": _modules(target, files, ",".join(sorted({b["kind"] for b in build_items}))),
        "entry_points": entries[:100],
        "configs": configs,
        "tests": tests_meta,
        "infra": dict(infra),
        "conventions": conventions,
        "coverage": {
            "supported": supported,
            "unsupported": unsupported,
            "scanned_source_files": scanned,
            "truncated": scanned >= max_scan,
        },
        "evidence": evidence,
        "status": "OK" if build_items and langs else "PARTIAL",
        "reason": "" if build_items and langs else "build file or source language not detected",
    }
    return profile


def write_profile(target: Path | str, root: Path | str, *, path: Path | None = None) -> dict:
    target = Path(target).resolve()
    profile = discover(target, root)
    out = Path(path) if path else target / ".openspec" / "project-profile.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(profile, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, out)
    profile["profile_path"] = str(out)
    return profile


def profile_is_fresh(target: Path | str, root: Path | str, path: Path | None = None) -> tuple[bool, str]:
    target = Path(target).resolve()
    out = Path(path) if path else target / ".openspec" / "project-profile.json"
    try:
        data = json.loads(out.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return False, "profile missing/unreadable"
    current = CG.fingerprint(target, root)["sha256"]
    if data.get("fingerprint") != current:
        return False, "profile fingerprint is stale"
    return True, ""
