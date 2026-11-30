"""Code asset registry and reuse decisions with real search evidence.

Assets are discovered from content markers and symbol names, never from a class
name alone. A reuse decision must cite executed searches and candidate files;
NEW is allowed only after at least two independent search strategies.
"""

from __future__ import annotations

import ast
import hashlib
import hmac
import json
import os
import re
import secrets
import time
import uuid
from contextlib import contextmanager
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

# Trusted search-evidence store. It lives inside the analysed project so that a
# record can only support a decision for that project, and each record is
# HMAC-signed by a controller key. A record copied into an analysis JSON is not
# trusted unless it resolves back to a signed store record.
WORKFLOW_ROOT = Path(__file__).resolve().parents[2]
EVIDENCE_DIR = Path(".flow") / "code-assets"
EVIDENCE_KEY_NAME = "evidence.key"
EVIDENCE_STORE_NAME = "search-evidence.jsonl"
EVIDENCE_VERSION = 1
SEARCH_KEY_ENV = "OPENSPEC_CODE_ASSETS_HMAC_KEY"
SEARCH_KEY_FILE_ENV = "OPENSPEC_CODE_ASSETS_HMAC_KEY_FILE"
SEARCH_SIG_ALG = "hmac-sha256"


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

    REUSE/EXTEND/REFACTOR must show an explainable reference (call, constructor,
    inheritance, injection or composition) to a candidate symbol. A declaration
    of the same name, a local variable, an import, a comment or a string is not
    reuse. NEW must resolve every query id back to a signed trusted record.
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
        observed, declarations, strong = [], [], []
        for name in names:
            ref = _reference_evidence(name, code)
            observed.append({"symbol": name, "kinds": ref["kinds"],
                             "declarations": ref["declarations"],
                             "ambiguous": ref["ambiguous"]})
            if ref["declarations"]:
                declarations.append({"symbol": name, "declarations": ref["declarations"]})
            hits = [k for k in ref["kinds"] if k in STRONG_REFERENCE_KINDS]
            if hits:
                strong.append({"symbol": name, "kinds": hits})
        if declarations:
            return {"ok": False,
                    "reason": "candidate declares the candidate symbol locally; a "
                              "declaration is not reuse of an existing component",
                    "checked": names[:10], "declarations": declarations[:10],
                    "evidence": observed[:10], "confidence": "none"}
        if strong:
            return {"ok": True, "reason": "candidate references reuse candidate",
                    "hit": [s["symbol"] for s in strong][:5],
                    "evidence": strong[:5], "observed": observed[:10],
                    "confidence": "high"}
        ambiguous = [o["symbol"] for o in observed if o["ambiguous"]]
        if ambiguous:
            return {"ok": False,
                    "reason": "ambiguous symbol occurrence without a provable call/"
                              "constructor/inheritance/injection/composition; manual "
                              "review required",
                    "checked": ambiguous[:10], "evidence": observed[:10],
                    "confidence": "none"}
        return {"ok": False,
                "reason": "candidate does not reference any reuse candidate symbol/file "
                          "with a call/constructor/inheritance/injection/composition",
                "checked": {"symbols": names[:10]}, "evidence": observed[:10],
                "confidence": "none"}
    if decision == "NEW":
        problems = _search_evidence_problems(analysis)
        if not analysis.get("reason"):
            problems.append("NEW lacks a reason")
        if problems:
            return {"ok": False, "reason": "; ".join(problems), "problems": problems}
        return {"ok": True, "reason": "NEW evidence verified against trusted queries",
                "queries": [s.get("query_id") for s in analysis.get("searches", [])
                            if s.get("executed")][:10]}
    return {"ok": False, "reason": f"unsupported decision {decision!r}"}


def verify_search_evidence(analysis: dict) -> dict:
    """Public gate helper: NEW query evidence must resolve to trusted records."""
    problems = _search_evidence_problems(analysis or {})
    if not (analysis or {}).get("reason"):
        problems.append("NEW lacks a reason")
    return {"ok": not problems, "problems": problems}


SEARCH_FIELDS = ("query_id", "target", "workspace", "fingerprint", "query_type",
                 "query", "tool", "executed_at", "result_sha256", "owner", "requirement")
BOUND_FIELDS = SEARCH_FIELDS + ("fingerprint_root", "source", "trust")


def _canon(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _evidence_root(target) -> Path:
    return Path(target).resolve() / EVIDENCE_DIR


def _key_id(key: bytes) -> str:
    return hashlib.sha256(key).hexdigest()[:16]


def _env_key() -> bytes | None:
    raw = os.environ.get(SEARCH_KEY_ENV)
    if raw:
        return raw.encode("utf-8")
    path = os.environ.get(SEARCH_KEY_FILE_ENV)
    if path and Path(path).is_file():
        return Path(path).read_bytes()
    return None


def _load_evidence_key(target, *, create: bool) -> bytes | None:
    key = _env_key()
    if key:
        return key
    path = _evidence_root(target) / EVIDENCE_KEY_NAME
    if path.is_file():
        return path.read_bytes()
    if not create:
        return None
    path.parent.mkdir(parents=True, exist_ok=True)
    key = secrets.token_bytes(32)
    fd = os.open(str(path), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as fh:
        fh.write(key)
        fh.flush()
        os.fsync(fh.fileno())
    return key


def _sign_like(value: dict, key: bytes) -> dict:
    payload = {k: v for k, v in value.items() if k != "signature"}
    return {"alg": SEARCH_SIG_ALG, "key_id": _key_id(key),
            "value": hmac.new(key, _canon(payload).encode("utf-8"),
                              hashlib.sha256).hexdigest()}


@contextmanager
def _store_lock(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a+b") as fh:
        try:
            import fcntl
            fcntl.flock(fh.fileno(), fcntl.LOCK_EX)
        except (ImportError, OSError):
            pass
        try:
            yield fh
        finally:
            try:
                import fcntl
                fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
            except (ImportError, OSError):
                pass


def _store_path(target) -> Path:
    return _evidence_root(target) / EVIDENCE_STORE_NAME


def _append_record(target, record: dict) -> None:
    path = _store_path(target)
    with _store_lock(path) as fh:
        fh.seek(0, os.SEEK_END)
        fh.write((json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n").encode("utf-8"))
        fh.flush()
        os.fsync(fh.fileno())


def _read_store(target) -> tuple[list[dict], str | None]:
    path = _store_path(target)
    if not path.exists():
        return [], "trusted search-evidence store is missing"
    records: list[dict] = []
    try:
        with path.open("r", encoding="utf-8") as fh:
            for lineno, line in enumerate(fh, 1):
                line = line.strip()
                if not line:
                    continue
                try:
                    rec = json.loads(line)
                except json.JSONDecodeError:
                    return records, f"trusted search-evidence store line {lineno} is corrupt"
                if not isinstance(rec, dict):
                    return records, f"trusted search-evidence store line {lineno} is not an object"
                records.append(rec)
    except OSError as exc:
        return records, f"trusted search-evidence store is unreadable ({type(exc).__name__})"
    return records, None


def lookup_search(target, query_id: str) -> dict | None:
    records, _problem = _read_store(target)
    for rec in records:
        if rec.get("query_id") == query_id:
            return rec
    return None


def record_search(target: Path | str, root: Path | str, *, query_type: str, query: str,
                  tool: str, owner: str, requirement: str, hits: list | None = None,
                  result: dict | None = None, trust: str = "tool",
                  fingerprint: str | None = None, change: str | None = None,
                  task: str | None = None) -> dict:
    """Record a query at the execution layer and persist a signed record.

    The returned dict is a copy of the trusted record. ``trust``/``source`` are
    audit labels only; trust comes from resolving ``query_id`` back to this
    signed store at verification time.
    """
    target = Path(target).resolve()
    payload_result = result if result is not None else {"hits": list(hits or [])}
    digest = hashlib.sha256(_canon(payload_result).encode("utf-8")).hexdigest()
    record = {
        "evidence_version": EVIDENCE_VERSION,
        "query_id": f"q-{uuid.uuid4().hex[:16]}",
        "target": str(target),
        "workspace": str(Path.cwd().resolve()),
        "fingerprint": fingerprint or CG.fingerprint(target, root)["sha256"][:16],
        "fingerprint_root": str(Path(root).resolve()),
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
        "change": change,
        "task": task,
        "source": "code_assets.record_search",
        "trust": trust if trust in ("tool", "human_review") else "tool",
        "executed": True,
    }
    try:
        key = _load_evidence_key(target, create=True)
    except OSError as exc:
        record["signature"] = None
        record["store_error"] = f"key:{type(exc).__name__}"
        return record
    if key:
        record["signature"] = _sign_like(record, key)
    else:
        # Key creation failed (e.g. read-only target): fail closed at verification.
        record["signature"] = None
    try:
        _append_record(target, record)
    except OSError as exc:
        record["store_error"] = f"{type(exc).__name__}"
    return record


def _current_fingerprint(target: str, root_hint) -> str:
    root = Path(root_hint) if root_hint else WORKFLOW_ROOT
    if not Path(root).is_dir():
        root = WORKFLOW_ROOT
    return CG.fingerprint(Path(target), root)["sha256"][:16]


def _compare_stored_search(entry: dict, stored: dict, analysis_target: str,
                           analysis: dict, current_fp: str) -> list[str]:
    problems: list[str] = []
    qid = entry.get("query_id")
    try:
        key = _load_evidence_key(analysis_target, create=False)
    except OSError:
        key = None
    if not key:
        problems.append(f"search {qid}: trusted store key unavailable; cannot verify signature")
    else:
        signature = stored.get("signature")
        if not isinstance(signature, dict):
            problems.append(f"search {qid}: trusted record signature is missing or malformed")
        else:
            want = _sign_like(stored, key)
            if (signature.get("alg") != SEARCH_SIG_ALG
                    or signature.get("key_id") != _key_id(key)
                    or not hmac.compare_digest(str(signature.get("value") or ""),
                                               str(want.get("value") or ""))):
                problems.append(f"search {qid}: trusted record signature mismatch "
                                f"(tampered or foreign)")
    for field in BOUND_FIELDS:
        if _canon(entry.get(field)) != _canon(stored.get(field)):
            problems.append(f"search {qid}: {field} differs from trusted record")
    if _norm_target(entry.get("target")) != analysis_target:
        problems.append(f"search {qid}: target does not match analysis target")
    if _norm_target(stored.get("target")) != analysis_target:
        problems.append(f"search {qid}: trusted record belongs to another project")
    if _canon(entry.get("result_summary")) != _canon(stored.get("result_summary")):
        problems.append(f"search {qid}: result summary differs from trusted record")
    if _canon(entry.get("hits")) != _canon(stored.get("hits")):
        problems.append(f"search {qid}: hits differ from trusted record")
    digest = hashlib.sha256(_canon(stored.get("result_summary")).encode("utf-8")).hexdigest()
    if stored.get("result_sha256") != digest:
        problems.append(f"search {qid}: trusted result hash does not match its payload")
    if entry.get("result_sha256") != digest:
        problems.append(f"search {qid}: result hash mismatch")
    for field in ("change", "task"):
        if _canon(entry.get(field)) != _canon(stored.get(field)):
            problems.append(f"search {qid}: {field} binding mismatch")
        if analysis.get(field) is not None and str(analysis.get(field)) != str(stored.get(field) or ""):
            problems.append(f"search {qid}: query belongs to another {field}")
    if stored.get("fingerprint") != current_fp:
        problems.append(f"search {qid}: code fingerprint is stale")
    if analysis.get("fingerprint") and stored.get("fingerprint") != analysis.get("fingerprint"):
        problems.append(f"search {qid}: analysis fingerprint differs from trusted record")
    return problems


def _norm_target(value) -> str:
    try:
        return str(Path(value).resolve())
    except (OSError, TypeError, ValueError):
        return ""


def _search_evidence_problems(analysis: dict) -> list[str]:
    problems = []
    searches = [s for s in (analysis.get("searches") or []) if isinstance(s, dict)
                and s.get("executed")]
    if len(searches) < 2:
        return ["NEW needs at least two executed searches"]
    analysis_target = _norm_target(analysis.get("target"))
    if not analysis_target:
        return ["NEW analysis has no target to bind queries to"]
    records, store_problem = _read_store(analysis_target)
    if store_problem:
        return [store_problem]
    by_id = {r.get("query_id"): r for r in records if isinstance(r, dict)}
    fp_cache: dict[str, str] = {}
    seen = set()
    for s in searches:
        qid = str(s.get("query_id") or "")
        missing = [f for f in SEARCH_FIELDS if not str(s.get(f) or "").strip()]
        if missing:
            problems.append(f"search {qid or '?'}: missing {','.join(missing)}")
            continue
        if not re.fullmatch(r"q-[0-9a-f]{16}", qid):
            problems.append(f"search {qid}: malformed query_id")
            continue
        stored = by_id.get(qid)
        if stored is None:
            problems.append(f"search {qid}: query_id not found in trusted evidence store")
            continue
        root_hint = stored.get("fingerprint_root")
        if root_hint not in fp_cache:
            fp_cache[root_hint] = _current_fingerprint(analysis_target, root_hint)
        problems.extend(_compare_stored_search(s, stored, analysis_target, analysis,
                                               fp_cache[root_hint]))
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


STRONG_REFERENCE_KINDS = frozenset({
    "constructor", "method_call", "static_call", "inheritance",
    "interface_impl", "dependency_injection", "composition", "delegation",
})
WEAK_REFERENCE_KINDS = frozenset({"type_reference"})

_CALL_KEYWORDS = frozenset({
    "new", "return", "throw", "if", "while", "for", "switch", "catch", "else",
    "do", "try", "await", "yield", "case", "typeof", "instanceof", "in", "of",
    "delete", "assert", "raise", "echo", "print",
})
_MODIFIERS = frozenset({
    "public", "private", "protected", "internal", "static", "final", "abstract",
    "synchronized", "native", "default", "override", "open", "suspend", "async",
    "export", "declare", "inline", "virtual", "sealed", "data", "companion",
    "const", "let", "var", "get", "set", "operator", "partial", "unsafe",
    "extern", "readonly",
})


def _ast_name(node) -> str | None:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return node.attr
    if isinstance(node, ast.Call):
        return _ast_name(node.func)
    return None


def _python_ast_evidence(symbol: str, code: str) -> dict | None:
    try:
        tree = ast.parse(code)
    except (SyntaxError, ValueError, MemoryError, RecursionError):
        return None
    kinds: set[str] = set()
    declarations: list[dict] = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if node.name == symbol:
                declarations.append({"kind": "function_declaration", "line": node.lineno})
        elif isinstance(node, ast.ClassDef):
            if node.name == symbol:
                declarations.append({"kind": "class_declaration", "line": node.lineno})
            for base in node.bases:
                if isinstance(base, ast.Name) and base.id == symbol:
                    kinds.add("inheritance")
                elif isinstance(base, ast.Attribute) and base.attr == symbol:
                    kinds.add("inheritance")
            for dec in node.decorator_list:
                if _ast_name(dec) == symbol:
                    kinds.add("dependency_injection")
        elif isinstance(node, ast.Call):
            func = node.func
            if isinstance(func, ast.Name) and func.id == symbol:
                kinds.add("method_call")
                if symbol[:1].isupper():
                    kinds.add("constructor")
            elif isinstance(func, ast.Attribute):
                if func.attr == symbol:
                    kinds.add("method_call")
                elif isinstance(func.value, ast.Name) and func.value.id == symbol:
                    kinds.add("static_call")
        elif isinstance(node, ast.Name) and node.id == symbol:
            kinds.add("type_reference")
        elif isinstance(node, ast.arg) and _ast_name(node.annotation) == symbol:
            kinds.add("type_reference")
    return {"kinds": sorted(kinds), "declarations": declarations}


def _text_evidence(symbol: str, code: str) -> dict:
    """Conservative regex evidence for languages without an in-process parser."""
    esc = re.escape(symbol)
    declarations: list[dict] = []
    if re.search(rf"\b(?:class|interface|enum|record|struct|trait|object|type|protocol)"
                 rf"\s+{esc}\b", code):
        declarations.append({"kind": "type_declaration"})
    if re.search(rf"\b(?:def|function|fn|fun|func)\s*\*?\s+{esc}\s*(?:\[[^\]]*\])?\s*\(", code):
        declarations.append({"kind": "function_declaration"})
    if re.search(rf"\b(?:const|let|var)\s+{esc}\s*(?::[^=;\n]+)?=", code) or re.search(
            rf"(?<![\w$.]){esc}\s*=\s*(?:async\s+)?(?:function\b|\([^()]*\)\s*=>"
            rf"|[A-Za-z_$][\w$]*\s*=>)", code):
        declarations.append({"kind": "assignment_declaration"})
    if re.search(rf"(?:^|[;{{}}])\s*(?:(?:public|private|protected|internal)\s+)*"
                 rf"{esc}\s*\([^()]*\)\s*(?:throws[^{{;]*)?\{{", code, re.M):
        declarations.append({"kind": "constructor_declaration"})
    if re.search(rf"\bfunc\s*\([^)]*\)\s*{esc}\s*\(", code):
        declarations.append({"kind": "method_declaration"})
    # Java/Kotlin/TS: a return type (or modifiers) before the name marks a
    # declaration; a bare call or a `new`/`return` prefix does not.
    decl_prefix = re.compile(
        r"(?:(?<![A-Za-z0-9_$])"
        r"(?:public|private|protected|internal|static|final|abstract|synchronized|native|"
        r"default|override|open|suspend|async|export|declare|inline|virtual|sealed|data|"
        r"companion|readonly|unsafe|extern)\s+)*"
        r"(?:(?<![A-Za-z0-9_$.])(?:<[^>\n]*>\s*)?(?:[A-Za-z_$][\w$]*(?:\s*<[^>\n]*>)?"
        r"(?:\s*\[\s*\])*\??\s+)+)$"
    )
    for m in re.finditer(rf"{esc}\s*\(", code):
        prefix = code[:m.start()]
        if not prefix or prefix.rstrip().endswith("."):
            continue
        pm = decl_prefix.search(prefix)
        if not pm:
            continue
        first = re.match(r"\s*(?:<[^>\n]*>\s*)?([A-Za-z_$][\w$]*)", pm.group(0))
        first_word = first.group(1) if first else ""
        if first_word in _CALL_KEYWORDS or first_word in _MODIFIERS:
            continue
        declarations.append({"kind": "method_declaration"})

    kinds: set[str] = set()
    if re.search(rf"\bnew\s+{esc}\s*(\(|<|\[)", code):
        kinds.add("constructor")
    for m in re.finditer(rf"(?<![\w$.]){esc}\s*\{{", code):
        context = code[max(0, m.start() - 48):m.start()]
        if re.search(r"\b(?:extends|implements|class|interface|enum|record|struct|trait|"
                     r"object|type|protocol|new)\s+$", context):
            continue
        kinds.add("constructor")
        break
    if re.search(rf"(?<![\w$.]){esc}\s*\.\s*[A-Za-z_$][\w$]*\s*\(", code):
        kinds.add("static_call")
    if re.search(rf"\.\s*{esc}\s*\(", code):
        kinds.add("method_call")
    if re.search(rf"(?<![\w$.]){esc}\s*\(", code):
        kinds.add("method_call")
    if re.search(rf"\bextends\s+{esc}\b", code):
        kinds.add("inheritance")
    if re.search(rf"\bimplements\s+[^{{]*\b{esc}\b", code):
        kinds.add("interface_impl")
    if re.search(rf"@(?:Autowired|Inject|Resource|Bean|Service|Component|Provides)\b"
                 rf"[\s\S]{{0,200}}?\b{esc}\b", code):
        kinds.add("dependency_injection")
    if re.search(rf"\b{esc}\s*::\s*\w+", code):
        kinds.add("delegation")
    field = re.search(rf"\b{esc}\s+([A-Za-z_$][\w$]*)\s*(?:[=;,)]|$)", code, re.M)
    if field and re.search(rf"\b{re.escape(field.group(1))}\s*\.\s*\w+\s*\(", code):
        kinds.add("composition")
    if (re.search(rf"\b{esc}\s*[<.\[]", code)
            or re.search(rf"\b{esc}\s+[A-Za-z_$][\w$]*\s*[=;,)]", code)):
        kinds.add("type_reference")
    return {"kinds": sorted(kinds), "declarations": declarations}


def _reference_evidence(symbol: str, code: str) -> dict:
    python = _python_ast_evidence(symbol, code)
    parsed = python if python is not None else _text_evidence(symbol, code)
    kinds = set(parsed["kinds"])
    declarations = parsed["declarations"]
    strong = kinds & STRONG_REFERENCE_KINDS
    weak = kinds & WEAK_REFERENCE_KINDS
    return {"kinds": sorted(kinds), "declarations": declarations,
            "ambiguous": bool(weak) and not strong and not declarations}


def _reuse_evidence(symbol: str, code: str) -> list[str]:
    """Backward-compatible view: recognised reference kinds only."""
    return _reference_evidence(symbol, code)["kinds"]


def write_analysis(target: Path | str, root: Path | str, out: Path | str, *,
                   requirement: str, **kwargs) -> dict:
    payload = analyze(requirement, target, root, **kwargs)
    path = Path(out)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return payload
