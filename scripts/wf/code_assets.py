"""Code asset registry and reuse decisions with real search evidence.

Assets are discovered from content markers and symbol names, never from a class
name alone. A reuse decision must cite executed searches and candidate files;
NEW is allowed only after at least two independent search strategies.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import time
import uuid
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
    try:
        fp = CG.fingerprint(target, root)["sha256"][:16]
    except Exception:  # noqa: BLE001 - fingerprint is best effort but must be stable
        fp = ""
    owner = "engineering-software-architect"
    if terms:
        # Strategy 1: asset metadata
        meta_hits = []
        for a in registry["assets"]:
            hay = " ".join([a["kind"], a["symbol"], a["file"]]).lower()
            if any(t in hay for t in terms):
                meta_hits.append(a["asset_id"])
        searches.append(record_search(
            target, root, query_type="asset-metadata", query=json.dumps(terms, ensure_ascii=False),
            tool="asset-registry", owner=owner, requirement=requirement,
            hits=meta_hits[:20], fingerprint=fp))
        # Strategy 2: content scan
        content_hits = []
        for t in terms[:5]:
            content_hits.extend(_content_scan(target, t))
        searches.append(record_search(
            target, root, query_type="content-scan",
            query=json.dumps(terms[:5], ensure_ascii=False),
            tool="content-scan", owner=owner, requirement=requirement,
            hits=sorted(set(content_hits))[:20], fingerprint=fp))
        # Strategy 3: path scan
        path_hits = [a["file"] for a in registry["assets"]
                     if any(t in a["file"].lower() for t in terms)]
        searches.append(record_search(
            target, root, query_type="path-scan", query=json.dumps(terms, ensure_ascii=False),
            tool="path-scan", owner=owner, requirement=requirement,
            hits=path_hits[:20], fingerprint=fp))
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
        searches.append(record_search(
            target, root, query_type="codegraph-query",
            query=json.dumps(terms[:3], ensure_ascii=False),
            tool=f"codegraph@{probe.get('version', '')}", owner=owner,
            requirement=requirement, hits=hits,
            result={"hits": hits, "exit": res.get("exit")}, fingerprint=fp))
    else:
        searches.append({"strategy": "codegraph-query", "query_type": "codegraph-query",
                         "executed": False, "reason": "codegraph unavailable or no terms"})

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
        "fingerprint": fp,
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

    REUSE/EXTEND/REFACTOR must cite a real symbol reference (call / constructor /
    inheritance / injection / type use) after comments and string literals are
    stripped. NEW must carry trustworthy query evidence, not just `executed`.
    """
    decision = analysis.get("decision")
    text = candidate_text or ""
    code = _strip_noise(text)
    if decision in ("REUSE", "EXTEND", "REFACTOR"):
        candidates = analysis.get("candidates") or []
        names = []
        for c in candidates:
            if c.get("symbol"):
                names.append(c["symbol"])
            elif c.get("file"):
                names.append(Path(c["file"]).stem)
        names = list(dict.fromkeys(n for n in names if n))
        hits, evidence, declared_only = [], [], []
        for name in names:
            kinds = _reuse_evidence(name, code)
            real = [k for k in kinds if k != "declaration"]
            if real:
                hits.append(name)
                evidence.append({"symbol": name, "kinds": real})
            elif kinds:
                declared_only.append(name)
        if hits:
            return {"ok": True, "reason": "candidate references reuse candidate",
                    "hit": hits[:5], "evidence": evidence[:5], "confidence": "high"}
        if declared_only:
            return {"ok": False,
                    "reason": "candidate only declares the symbol; no call/reference/injection",
                    "checked": names[:10], "evidence": []}
        return {"ok": False,
                "reason": "candidate does not reference any reuse candidate symbol/file",
                "checked": {"symbols": names[:10]}}
    if decision == "NEW":
        problems = _search_evidence_problems(analysis)
        if not analysis.get("reason"):
            problems.append("NEW lacks a reason")
        if problems:
            return {"ok": False, "reason": "; ".join(problems)}
        return {"ok": True, "reason": "NEW evidence present",
                "queries": [s.get("query_id") for s in analysis.get("searches", [])
                            if s.get("executed")][:10]}
    return {"ok": False, "reason": f"unsupported decision {decision!r}"}


SEARCH_FIELDS = ("query_id", "target", "workspace", "fingerprint", "query_type",
                 "query", "tool", "executed_at", "result_sha256", "owner", "requirement")


def record_search(target: Path | str, root: Path | str, *, query_type: str, query: str,
                  tool: str, owner: str, requirement: str, hits: list | None = None,
                  result: dict | None = None, trust: str = "tool",
                  fingerprint: str | None = None) -> dict:
    """Record a query at the execution layer; agents cannot self-attest this."""
    target = Path(target).resolve()
    payload_result = result if result is not None else {"hits": list(hits or [])}
    digest = hashlib.sha256(
        json.dumps(payload_result, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
    return {
        "query_id": f"q-{uuid.uuid4().hex[:16]}",
        "target": str(target),
        "workspace": str(Path.cwd()),
        "fingerprint": fingerprint or CG.fingerprint(target, root)["sha256"][:16],
        "query_type": query_type,
        "strategy": query_type,
        "query": query,
        "tool": tool,
        "executed_at": _now(),
        "result_summary": payload_result,
        "result_sha256": digest,
        "hits": list(hits or []),
        "owner": owner,
        "requirement": requirement,
        "source": "code_assets.record_search",
        "trust": trust if trust in ("tool", "human_review") else "tool",
        "executed": True,
    }


def _search_evidence_problems(analysis: dict) -> list[str]:
    problems = []
    searches = [s for s in (analysis.get("searches") or []) if s.get("executed")]
    if len(searches) < 2:
        return ["NEW needs at least two executed searches"]
    seen = set()
    for s in searches:
        missing = [f for f in SEARCH_FIELDS if not str(s.get(f) or "").strip()]
        if missing:
            problems.append(f"search {s.get('query_id') or '?'}: missing {','.join(missing)}")
            continue
        if s.get("source") != "code_assets.record_search" and s.get("trust") not in (
                "tool", "human_review"):
            problems.append(f"search {s.get('query_id')} is not from a trusted execution layer")
            continue
        if not re.fullmatch(r"[0-9a-f]{64}", str(s.get("result_sha256"))):
            problems.append(f"search {s.get('query_id')}: bad result hash")
        if analysis.get("target") and s.get("target") != str(Path(analysis["target"]).resolve()):
            problems.append(f"search {s.get('query_id')}: target does not match analysis target")
        if analysis.get("fingerprint") and s.get("fingerprint") != analysis["fingerprint"]:
            problems.append(f"search {s.get('query_id')}: code fingerprint is stale")
        seen.add((s.get("query_type"), s.get("query")))
    if len(seen) < 2:
        problems.append("NEW needs two distinct query strategies/content")
    return problems


def _strip_noise(text: str) -> str:
    """Remove comments and string literals so they cannot count as reuse evidence."""
    out, i, n = [], 0, len(text)
    while i < n:
        c = text[i]
        if c == "/" and i + 1 < n and text[i + 1] == "/":
            j = text.find("\n", i)
            if j == -1:
                break
            out.append(" " * (j - i))
            i = j
            continue
        if c == "/" and i + 1 < n and text[i + 1] == "*":
            j = text.find("*/", i + 2)
            if j == -1:
                break
            seg = text[i:j + 2]
            out.append("".join("\n" if ch == "\n" else " " for ch in seg))
            i = j + 2
            continue
        if c == "#" and (i == 0 or text[i - 1] != "$"):
            j = text.find("\n", i)
            if j == -1:
                break
            out.append(" " * (j - i))
            i = j
            continue
        if c in ('"', "'", "`"):
            quote, j = c, i + 1
            while j < n:
                if text[j] == "\\":
                    j += 2
                    continue
                if text[j] == quote:
                    break
                if text[j] == "\n" and quote != "`":
                    break
                j += 1
            seg = text[i:j + 1]
            out.append("".join("\n" if ch == "\n" else " " for ch in seg))
            i = j + 1
            continue
        out.append(c)
        i += 1
    return "".join(out)


def _reuse_evidence(symbol: str, code: str) -> list[str]:
    esc = re.escape(symbol)
    # A function definition is not a call/reference to an existing component.
    code = re.sub(rf"\b(def|function)\s+{esc}\s*\(", " ", code)
    kinds = []
    if re.search(rf"\bnew\s+{esc}\s*(\(|<)", code):
        kinds.append("constructor")
    if re.search(rf"\.\s*{esc}\s*\(", code) or re.search(rf"(?<![\w.]){esc}\s*\(", code):
        kinds.append("method_call")
    if re.search(rf"\bextends\s+{esc}\b", code) or re.search(rf"\bimplements\s+[^{{]*\b{esc}\b", code):
        kinds.append("inheritance")
    if re.search(rf"@(?:Autowired|Inject|Resource)[\s\S]{{0,200}}?\b{esc}\b", code):
        kinds.append("dependency_injection")
    if (re.search(rf"\b{esc}\s*[<.]", code)
            or re.search(rf"\b{esc}\s+[A-Za-z_]\w*\s*[=;,)]", code)):
        kinds.append("type_reference")
    if re.search(rf"\b(class|interface|enum|record)\s+{esc}\b", code):
        kinds.append("declaration")
    return kinds


def write_analysis(target: Path | str, root: Path | str, out: Path | str, *,
                   requirement: str, **kwargs) -> dict:
    payload = analyze(requirement, target, root, **kwargs)
    path = Path(out)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return payload
