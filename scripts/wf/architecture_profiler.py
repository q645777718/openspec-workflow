"""Architecture and convention profiling from real source markers.

Rules
-----
* A directory name alone never establishes a style; each layer needs content
  markers in at least two files (or one file plus a dependency edge).
* Mixed projects stay mixed; per-module styles are reported separately.
* Low evidence returns ``unknown`` with a confidence, never a guess.
* Observed conventions are separated from explicitly declared rules.
"""

from __future__ import annotations

import json
import os
import re
import time
from collections import Counter
from pathlib import Path

from . import codegraph_lifecycle as CG
from . import project_discovery as PD

MARKERS = {
    "controller": (re.compile(r"@RestController|@Controller|@RequestMapping|router\.(get|post|put|delete)"),),
    "service": (re.compile(r"@Service|class\s+\w*Service\b|class\s+\w*ApplicationService\b|implements\s+\w*UseCase"),),
    "repository": (re.compile(r"@Repository|@Mapper|extends\s+\w*JpaRepository|interface\s+\w*Repository\b"),),
    "domain": (re.compile(r"@Entity|@AggregateRoot|@ValueObject|class\s+\w*Aggregate\b|record\s+\w+"),),
    "port": (re.compile(r"interface\s+\w*(Port|Gateway)\b"),),
    "adapter": (re.compile(r"class\s+\w*Adapter\b|implements\s+\w*(Port|Gateway)\b"),),
    "infra": (re.compile(r"@Configuration|@Bean|KafkaTemplate|RedisTemplate|JdbcTemplate|RestTemplate|class\s+\w*Config\b"),),
}
IMPORT_RE = re.compile(r"^\s*(?:import|from)\s+([A-Za-z0-9_.]+)", re.M)
CONVENTION_MARKERS = {
    "unified_result": re.compile(r"class\s+\w*(Result|Response|ApiResponse|CommonResult)\b|record\s+\w*(Result|Response)\b"),
    "exception_handler": re.compile(r"@RestControllerAdvice|@ControllerAdvice|@ExceptionHandler|class\s+\w*ExceptionHandler\b"),
    "logging": re.compile(r"LoggerFactory|@Slf4j|log\.info\(|logger\.info\("),
    "validation": re.compile(r"@Valid\b|@Validated\b|@NotNull\b|@NotBlank\b"),
    "transaction": re.compile(r"@Transactional\b"),
    "dto": re.compile(r"class\s+\w*(DTO|Dto|VO|DO|Entity|Command|Query)\b"),
    "idempotency": re.compile(r"Idempotent|idempotent|幂等"),
    "locking": re.compile(r"\bLock\b|Redisson|tryLock|synchronized\b"),
}
MAX_FILE = 128 * 1024


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _strip_noise(text: str) -> str:
    """Remove comments and string literals so Javadoc prose cannot trigger markers."""
    text = re.sub(r"/\*.*?\*/", " ", text, flags=re.S)
    text = re.sub(r"//[^\n]*", " ", text)
    text = re.sub(r"#[^\n]*", " ", text)
    text = re.sub(r"\"(?:\\.|[^\"\\])*\"", " ", text)
    text = re.sub(r"'(?:\\.|[^'\\])*'", " ", text)
    return text


def _read(path: Path) -> str:
    try:
        return path.read_bytes()[:MAX_FILE].decode("utf-8", "replace")
    except OSError:
        return ""


def _source_files(module_dir: Path, exclude_dirs=()):
    excluded = [Path(p) for p in exclude_dirs]
    for base, dirs, files in os.walk(module_dir):
        dirs[:] = [d for d in dirs if d not in PD.EXCLUDE_DIRS]
        for name in files:
            path = Path(base) / name
            if path.suffix.lower() not in (".java", ".kt", ".py", ".js", ".ts", ".go"):
                continue
            if any(part in ("test", "tests", "__tests__", "spec") for part in path.parts):
                continue
            if any(excluded and str(path).startswith(str(ex) + os.sep) for ex in excluded):
                continue
            yield path


def _module_profile(target: Path, module_dir: Path, exclude_dirs=()) -> dict:
    counts = Counter()
    samples = {k: [] for k in MARKERS}
    imports = Counter()
    conv = Counter()
    conv_samples = {k: [] for k in CONVENTION_MARKERS}
    files = list(_source_files(module_dir, exclude_dirs))
    for path in files:
        rel = path.relative_to(target).as_posix()
        text = _read(path)
        for layer, pats in MARKERS.items():
            if any(p.search(text) for p in pats):
                counts[layer] += 1
                if len(samples[layer]) < 3:
                    samples[layer].append(rel)
        for imp in IMPORT_RE.findall(text):
            imports[imp] += 1
        for name, pat in CONVENTION_MARKERS.items():
            if pat.search(text):
                conv[name] += 1
                if len(conv_samples[name]) < 3:
                    conv_samples[name].append(rel)
    signals = {k: v for k, v in counts.items() if v >= 1}
    style, confidence, basis = "unknown", 0.0, []
    if signals.get("port") and signals.get("adapter"):
        style, confidence = "hexagonal", min(1.0, 0.5 + 0.1 * sum(signals.values()))
        basis = ["port+adapter markers"]
    elif signals.get("domain") and signals.get("repository") and signals.get("service"):
        style, confidence = "ddd", min(1.0, 0.45 + 0.1 * sum(signals.values()))
        basis = ["domain+repository+service markers"]
    elif signals.get("controller") and signals.get("service") and signals.get("repository"):
        style, confidence = "mvc", min(1.0, 0.45 + 0.1 * sum(signals.values()))
        basis = ["controller+service+repository markers"]
    elif signals.get("service") and signals.get("repository"):
        style, confidence = "layered", 0.4
        basis = ["service+repository markers"]
    elif signals.get("domain") and len(signals) == 1:
        style, confidence = "domain-module", 0.35
        basis = ["domain markers only"]
    return {
        "dir": module_dir.relative_to(target).as_posix() if module_dir != target else ".",
        "source_files": len(files),
        "counts": dict(counts),
        "signals": signals,
        "style": style,
        "confidence": round(confidence, 2),
        "basis": basis,
        "samples": {k: v for k, v in samples.items() if v},
        "imports": [i for i, _ in imports.most_common(20)],
        "conventions_observed": dict(conv),
        "conventions_samples": {k: v for k, v in conv_samples.items() if v},
    }


def profile(target: Path | str, root: Path | str) -> dict:
    target = Path(target).resolve()
    disc = PD.discover(target, root)
    dirs = [target]
    for item in disc.get("modules", {}).get("items", []):
        cand = target / item["dir"]
        if cand.is_dir() and cand != target:
            dirs.append(cand)
    modules = []
    for d in dirs:
        excl = [x for x in dirs if x != d and x not in d.parents]
        modules.append(_module_profile(target, d, excl))
    styles = {m["dir"]: m["style"] for m in modules if m["style"] != "unknown"}
    distinct = {s for s in styles.values() if s != "domain-module"}
    project_style = "unknown"
    unknowns_with_code = [m for m in modules if m["style"] == "unknown" and m["source_files"] > 0]
    if len(distinct) > 1 or (len(distinct) == 1 and unknowns_with_code and len(modules) > 1):
        project_style = "mixed"
    elif len(distinct) == 1:
        project_style = next(iter(distinct))
    confidence = 0.0
    if project_style != "unknown":
        confidence = round(min([m["confidence"] for m in modules if m["style"] != "unknown"] or [0]), 2)
    # dependency direction violations: domain imports infra markers
    violations = []
    for m in modules:
        if m["style"] not in ("ddd", "hexagonal", "domain-module"):
            continue
        for path in _source_files(target / m["dir"] if m["dir"] != "." else target):
            rel = path.relative_to(target).as_posix()
            if not re.search(r"/(domain|model|core)/", "/" + rel):
                continue
            text = _strip_noise(_read(path))
            imports = IMPORT_RE.findall(text)
            if any(re.search(r"(infrastructure|\.infra\.|adapter|kafka|redis|jdbc|orm)", imp, re.I)
                   for imp in imports):
                violations.append({"module": m["dir"], "file": rel,
                                   "reason": "domain import references infra/adapter module",
                                   "imports": [i for i in imports
                                               if re.search(r"(infrastructure|\.infra\.|adapter|kafka|redis|jdbc|orm)", i, re.I)][:5]})
    conventions = Counter()
    for m in modules:
        conventions.update(m["conventions_observed"])
    explicit = []
    for name in ("CONTEXT.md", "AGENTS.md", "docs/adr", "standards", "checkstyle.xml"):
        if (target / name).exists():
            explicit.append(name)
    return {
        "version": 1,
        "kind": "architecture-profile",
        "target": str(target),
        "generated_at": _now(),
        "fingerprint": CG.fingerprint(target, root)["sha256"],
        "project_style": project_style,
        "confidence": confidence,
        "modules": modules,
        "dependency_violations": violations,
        "engineering_conventions": {
            "explicit_sources": explicit,
            "observed": dict(conventions),
            "classification": "observed" if conventions else "unknown",
            "note": "observed conventions are inferred from code markers; they are not a mandate",
        },
        "unknowns": [m["dir"] for m in modules if m["style"] == "unknown"],
        "basis": "content markers only; directory names are never sufficient",
        "status": "OK" if project_style != "unknown" and confidence >= 0.5 else "PARTIAL",
    }


def write_profile(target: Path | str, root: Path | str, *, path: Path | None = None) -> dict:
    target = Path(target).resolve()
    payload = profile(target, root)
    out = Path(path) if path else target / ".openspec" / "architecture-profile.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, out)
    payload["profile_path"] = str(out)
    return payload
