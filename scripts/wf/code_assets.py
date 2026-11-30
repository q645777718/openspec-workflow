"""Code asset registry and reuse decisions with real search evidence.

Assets are discovered from content markers and symbol names, never from a class
name alone. A reuse decision must cite executed searches and candidate files;
NEW is allowed only after at least two independent search strategies.
"""

from __future__ import annotations

import json
import os
import re
import time
from pathlib import Path

from . import codegraph_lifecycle as CG
from . import project_discovery as PD

ASSET_MARKERS = {
    "idempotency": (re.compile(r"Idempotent|idempotent|幂等"),),
    "lock": (re.compile(r"LockManager|RedisLock|DistributedLock|tryLock"),),
    "cache": (re.compile(r"CacheManager|@Cacheable|RedisTemplate|LocalCache"),),
    "result": (re.compile(r"class\s+\w*(CommonResult|ApiResponse|Result)\b"),),
    "exception_handler": (re.compile(r"@RestControllerAdvice|@ControllerAdvice|GlobalExceptionHandler"),),
    "publisher": (re.compile(r"MessagePublisher|KafkaTemplate|RabbitTemplate|EventPublisher"),),
    "retry": (re.compile(r"RetryExecutor|@Retryable|RetryTemplate"),),
    "threadpool": (re.compile(r"ThreadPoolTaskExecutor|ExecutorService|ThreadPoolExecutor"),),
    "tracing": (re.compile(r"Tracer|MDC\.put|Span\b"),),
    "serialization": (re.compile(r"class\s+\w*(Serializer|Codec)\b"),),
    "validator": (re.compile(r"@Validated|class\s+\w*Validator\b"),),
    "formatter": (re.compile(r"class\s+\w*Formatter\b"),),
}
SYMBOL_RE = re.compile(r"(?:class|interface|enum|record|def)\s+([A-Za-z_][A-Za-z0-9_]*)")
MAX_FILE = 128 * 1024


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _read(path: Path) -> str:
    try:
        return path.read_bytes()[:MAX_FILE].decode("utf-8", "replace")
    except OSError:
        return ""


def _sources(target: Path):
    for base, dirs, files in os.walk(target):
        dirs[:] = [d for d in dirs if d not in PD.EXCLUDE_DIRS]
        for name in files:
            if Path(name).suffix.lower() in (".java", ".kt", ".py", ".js", ".ts", ".go"):
                yield Path(base) / name


def discover(target: Path | str, root: Path | str) -> dict:
    target = Path(target).resolve()
    assets = []
    fp = CG.fingerprint(target, root)["sha256"][:16]
    for path in _sources(target):
        text = _read(path)
        rel = path.relative_to(target).as_posix()
        is_test = any(x in rel for x in ("src/test", "tests/", "__tests__", "spec/"))
        symbol = ""
        m = SYMBOL_RE.search(text)
        if m:
            symbol = m.group(1)
        for kind, pats in ASSET_MARKERS.items():
            if not any(p.search(text) for p in pats):
                continue
            line = 1
            for i, ln in enumerate(text.splitlines(), 1):
                if any(p.search(ln) for p in pats):
                    line = i
                    break
            assets.append({
                "asset_id": f"{kind}:{rel}:{line}",
                "kind": kind,
                "module": rel.split("/src/")[0] if "/src/" in rel else (rel.split("/")[0] if "/" in rel else "."),
                "file": rel,
                "line": line,
                "symbol": symbol,
                "is_test": is_test,
                "deprecated": bool(re.search(r"@Deprecated|deprecated\s*=\s*true", text)),
                "sha256": fp,
            })
    symbols = {a["symbol"] for a in assets if a["symbol"]}
    refs = {s: set() for s in symbols}
    if symbols:
        for path in _sources(target):
            rel = path.relative_to(target).as_posix()
            text = _read(path)
            for s in symbols:
                if s in text:
                    refs[s].add(rel)
    for a in assets:
        others = sorted(r for r in refs.get(a["symbol"], set()) if r != a["file"])
        a["callers"] = others[:10]
    return {
        "version": 1,
        "kind": "code-assets",
        "target": str(target),
        "generated_at": _now(),
        "assets": assets,
        "counts": {k: sum(1 for a in assets if a["kind"] == k) for k in ASSET_MARKERS},
        "disclaimer": "markers indicate candidates; semantic fit requires reading the code",
    }


ALIASES = {
    "幂等": "idempotent", "锁": "lock", "缓存": "cache", "重试": "retry",
    "结果": "result", "消息": "publisher", "线程池": "threadpool",
    "校验": "validator", "序列化": "serialization", "追踪": "tracing",
}


def _terms(requirement: str) -> list[str]:
    out: list[str] = []
    for tok in re.findall(r"[A-Za-z_][A-Za-z0-9_]{1,}|[\u4e00-\u9fff]{2,}", requirement or ""):
        tok = tok.lower()
        if tok not in out:
            out.append(tok)
        for zh, en in ALIASES.items():
            if zh in tok and en not in out:
                out.append(en)
        if re.fullmatch(r"[\u4e00-\u9fff]{2,}", tok):
            for i in range(len(tok) - 1):
                bg = tok[i:i + 2]
                if bg not in out:
                    out.append(bg)
    return out[:20]


def _content_scan(target: Path, term: str) -> list[str]:
    hits = []
    for path in _sources(target):
        if term.lower() in _read(path).lower():
            hits.append(path.relative_to(target).as_posix())
            if len(hits) >= 20:
                break
    return hits


def analyze(requirement: str, target: Path | str, root: Path | str,
            assets: dict | None = None, *, kind_hint: str | None = None) -> dict:
    target = Path(target).resolve()
    registry = assets or discover(target, root)
    terms = _terms(requirement)
    searches = []
    candidates = []
    if terms:
        # Strategy 1: asset metadata
        meta_hits = []
        for a in registry["assets"]:
            hay = " ".join([a["kind"], a["symbol"], a["file"]]).lower()
            if any(t in hay for t in terms):
                meta_hits.append(a["asset_id"])
        searches.append({"strategy": "asset-metadata", "query": terms, "hits": meta_hits[:20],
                         "executed": True})
        # Strategy 2: content scan
        content_hits = []
        for t in terms[:5]:
            content_hits.extend(_content_scan(target, t))
        searches.append({"strategy": "content-scan", "query": terms[:5],
                         "hits": sorted(set(content_hits))[:20], "executed": True})
        # Strategy 3: path scan
        path_hits = [a["file"] for a in registry["assets"]
                     if any(t in a["file"].lower() for t in terms)]
        searches.append({"strategy": "path-scan", "query": terms, "hits": path_hits[:20],
                         "executed": True})
    # Strategy 4: CodeGraph (optional; NE is recorded, never fabricated)
    probe = CG.probe(root)
    if probe.get("ok") and terms:
        res = CG._run([probe["exe"], "query", " ".join(terms[:3]), "--json", "-p", str(target),
                       "--limit", "20"], timeout=60)
        hits = []
        try:
            data = json.loads(res.get("stdout") or "[]")
            if isinstance(data, dict):
                data = data.get("results") or data.get("symbols") or []
            hits = [h.get("file") or h.get("path") for h in data if isinstance(h, dict)][:20]
        except json.JSONDecodeError:
            hits = []
        searches.append({"strategy": "codegraph-query", "query": terms[:3],
                         "hits": hits, "executed": True, "exit": res.get("exit")})
    else:
        searches.append({"strategy": "codegraph-query", "executed": False,
                         "reason": "codegraph unavailable or no terms"})

    hit_ids = set()
    for s in searches:
        if s["strategy"] == "asset-metadata":
            hit_ids.update(s["hits"])
    for a in registry["assets"]:
        if a.get("is_test"):
            continue
        if a["asset_id"] in hit_ids or any(t in (a["symbol"] or "").lower() for t in terms):
            if kind_hint and a["kind"] != kind_hint:
                continue
            candidates.append(a)
    # rank by number of term hits in symbol/kind/file
    def score(a):
        hay = " ".join([a["kind"], a["symbol"] or "", a["file"]]).lower()
        return sum(1 for t in terms if t in hay)
    candidates.sort(key=score, reverse=True)
    candidates = candidates[:10]

    if candidates:
        top = candidates[0]
        if top["deprecated"]:
            decision, reason = "REFACTOR", "top candidate is deprecated; refactor before reuse"
        else:
            decision, reason = "REUSE", "matching candidate found; verify semantics before use"
    else:
        executed = [s for s in searches if s.get("executed")]
        decision = "NEW" if len(executed) >= 2 else "BLOCKED"
        reason = (f"no candidate after {len(executed)} search strategies"
                  if decision == "NEW" else "insufficient search evidence for NEW")
    return {
        "version": 1,
        "kind": "reuse-analysis",
        "target": str(target),
        "requirement": requirement,
        "terms": terms,
        "generated_at": _now(),
        "searches": searches,
        "candidates": candidates,
        "decision": decision,
        "reason": reason,
        "requires_semantic_review": bool(candidates),
        "rule": "REUSE -> EXTEND -> REFACTOR -> NEW; NEW needs >=2 executed searches",
    }


def verify_applied(analysis: dict, candidate_text: str) -> dict:
    """Verify a generated candidate actually follows the reuse decision.

    REUSE/EXTEND/REFACTOR must reference at least one candidate symbol or file;
    NEW must carry a reason and >=2 executed searches.
    """
    decision = analysis.get("decision")
    text = candidate_text or ""
    if decision in ("REUSE", "EXTEND", "REFACTOR"):
        candidates = analysis.get("candidates") or []
        symbols = [c.get("symbol") for c in candidates if c.get("symbol")]
        files = [Path(c.get("file", "")).name for c in candidates if c.get("file")]
        hit = [s for s in symbols if s and s in text] + [f for f in files if f and f in text]
        if not hit:
            return {"ok": False,
                    "reason": "candidate does not reference any reuse candidate symbol/file",
                    "checked": {"symbols": symbols[:10], "files": files[:10]}}
        return {"ok": True, "reason": "candidate references reuse candidate", "hit": hit[:5]}
    if decision == "NEW":
        executed = [s for s in analysis.get("searches", []) if s.get("executed")]
        if not analysis.get("reason") or len(executed) < 2:
            return {"ok": False, "reason": "NEW lacks reason or >=2 executed searches"}
        return {"ok": True, "reason": "NEW evidence present"}
    return {"ok": False, "reason": f"unsupported decision {decision!r}"}


def write_analysis(target: Path | str, root: Path | str, out: Path | str, *,
                   requirement: str, **kwargs) -> dict:
    payload = analyze(requirement, target, root, **kwargs)
    path = Path(out)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return payload
