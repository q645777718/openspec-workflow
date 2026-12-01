"""OS-level isolation for worker and test processes.

A Git worktree is *not* a security sandbox. On macOS we wrap the child process
in ``sandbox-exec`` with a generated SBPL profile; elsewhere we report the mode
as NOT EVALUATED unless an equivalent mechanism is present. We never claim a
mode is PASS when no enforcement was actually applied.
"""

from __future__ import annotations

import atexit
import hashlib
import json
import os
import platform
import shutil
import subprocess
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

from .errors import Blocked, NotEvaluated

_SECRET_DIRS = (
    ".zcode", ".ssh", ".aws", ".gnupg", ".config/gcloud", ".kube",
    ".docker/config.json", ".netrc", ".npmrc",
)


@dataclass(frozen=True)
class SandboxSpec:
    allow_network: bool
    write_roots: tuple[Path, ...]
    read_deny: tuple[Path, ...] = field(default_factory=tuple)
    backend: str = "auto"


def probe(backend: str = "auto") -> dict:
    """Return an honest capability description. No side effects."""
    system = platform.system()
    has_sbx = shutil.which("sandbox-exec") is not None
    has_bwrap = shutil.which("bwrap") is not None
    if backend == "auto":
        backend = "sandbox-exec" if (system == "Darwin" and has_sbx) else "bwrap" if has_bwrap else "none"
    available = (backend == "sandbox-exec" and has_sbx) or (backend == "bwrap" and has_bwrap)
    # Only sandbox-exec is implemented. A present bwrap binary is a capability,
    # not enforcement: claiming ``enforced`` here would make callers (and the
    # isolation test) treat an unimplemented backend as a passing sandbox.
    implemented = backend == "sandbox-exec" and has_sbx
    enforced = bool(available and implemented)
    if enforced:
        note = ""
    elif available:
        note = f"{backend} backend detected but not implemented; strong isolation NOT EVALUATED"
    else:
        note = "no supported OS sandbox; strong isolation NOT EVALUATED"
    return {
        "platform": system,
        "requested": backend,
        "available": available,
        "implemented": implemented,
        "enforced": enforced,
        "mechanism": backend if available else "none",
        "note": note,
    }


def _q(path: Path) -> str:
    text = str(path)
    if '"' in text or "\n" in text:
        raise NotEvaluated("path cannot be expressed in a sandbox profile")
    return f'"{text}"'


def sandbox_exec_profile(spec: SandboxSpec, workdir: Path) -> str:
    lines = [
        "(version 1)",
        "(deny default)",
        "(allow process*)",
        "(allow signal)",
        "(allow sysctl-read)",
        "(allow mach-lookup)",
        "(allow file-read-metadata)",
        "(allow file-read*)",
    ]
    home = Path.home()
    deny = list(spec.read_deny)
    for name in _SECRET_DIRS:
        deny.append(home / name)
    for path in deny:
        lines.append(f"(deny file-read* (subpath {_q(Path(path))}))")
    roots = list(spec.write_roots) + [workdir, Path(tempfile.gettempdir())]
    for root in roots:
        lines.append(f"(allow file-write* (subpath {_q(Path(root))}))")
    # TTY/device writes some runtimes perform for logging.
    lines.append('(allow file-write-data (literal "/dev/null") (literal "/dev/stdout") (literal "/dev/stderr"))')
    lines.append("(allow network*)" if spec.allow_network else "(deny network*)")
    return "\n".join(lines) + "\n"


class Sandbox:
    """Context manager producing the argv prefix and owning the profile file."""

    def __init__(self, spec: SandboxSpec, workdir: Path):
        self.spec = spec
        self.workdir = Path(workdir)
        self._path: Path | None = None
        self.info = probe(spec.backend)

    @property
    def enforced(self) -> bool:
        return bool(self.info.get("enforced"))

    def __enter__(self):
        if self.spec.backend in ("auto", "sandbox-exec") and self.info["mechanism"] == "sandbox-exec":
            profile = sandbox_exec_profile(self.spec, self.workdir)
            fd, name = tempfile.mkstemp(prefix="openspec-sandbox-", suffix=".sb")
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                fh.write(profile)
            os.chmod(name, 0o600)
            self._path = Path(name)
            atexit.register(self._cleanup)
        elif self.spec.backend not in ("auto", "sandbox-exec", "none") or self.info["mechanism"] == "bwrap":
            raise NotEvaluated("bubblewrap backend is not implemented; refusing to fake isolation")
        return self

    def __exit__(self, *exc):
        self._cleanup()
        return False

    def _cleanup(self):
        if self._path and self._path.exists():
            try:
                self._path.unlink()
            except OSError:
                pass
            self._path = None

    def argv(self, argv: list[str]) -> list[str]:
        if self._path is None:
            return argv
        return ["sandbox-exec", "-f", str(self._path), *argv]

    def run(self, argv, *, input=None, env=None, timeout=60, cwd=None):
        return subprocess.run(
            self.argv(argv), input=input, env=env, timeout=timeout, cwd=cwd,
            capture_output=True, text=True,
        )


def require_enforced(spec: SandboxSpec, workdir: Path, what: str) -> Sandbox:
    """Open a sandbox, raising Blocked when strong isolation was demanded but is absent."""
    box = Sandbox(spec, workdir)
    if not box.enforced:
        raise Blocked(f"{what} requires OS-level isolation, but none is available on this host")
    return box


def readable_under_sandbox(spec: SandboxSpec, workdir: Path, interpreter: str,
                           paths: list[Path]) -> dict:
    """Probe whether a sandboxed child can actually read protected files.

    Some hosts run a content-encryption/DLP agent that serves ciphertext or
    EACCES to non-whitelisted (sandboxed) processes. Running real code under
    such a sandbox is impossible; we must detect that and never claim the
    isolation dimension passed.
    """
    paths = [Path(p) for p in paths]
    if interpreter == "node":
        script = ("const fs=require('fs');for(const p of process.argv.slice(1)){"
                  "try{fs.readFileSync(p)}catch(e){console.log('DENIED '+p+':'+(e.code||''));"
                  "process.exit(9)}}console.log('OK');")
        argv = ["node", "-e", script, *map(str, paths)]
    else:
        script = ("import sys\n"
                  "for p in sys.argv[1:]:\n"
                  "    try:\n"
                  "        open(p,'rb').read()\n"
                  "    except OSError as e:\n"
                  "        print('DENIED', p, e.errno); sys.exit(9)\n"
                  "print('OK')\n")
        argv = ["python3", "-c", script, *map(str, paths)]
    try:
        with Sandbox(spec, workdir) as box:
            proc = box.run(argv, timeout=60, cwd=str(workdir))
    except NotEvaluated as exc:
        return {"ok": False, "detail": str(exc)}
    ok = proc.returncode == 0 and "OK" in proc.stdout
    return {"ok": ok, "detail": (proc.stdout + proc.stderr).strip()[:300],
            "returncode": proc.returncode}


_SKIP_DIRS = {".bin", ".cache", ".git"}
_SKIP_FILES = {".package-lock.json", ".DS_Store"}


def _copy_plain(src: Path, dst: Path) -> tuple[int, int]:
    """Copy through Python IO so a host content-encryption filter cannot hand the
    sandboxed child ciphertext. Returns (files, bytes)."""
    files = total = 0
    if src.is_symlink():
        return files, total
    for root, dirnames, filenames in os.walk(src):
        dirnames[:] = sorted(d for d in dirnames if d not in _SKIP_DIRS and not d.startswith("."))
        rel = Path(root).relative_to(src)
        (dst / rel).mkdir(parents=True, exist_ok=True)
        for name in filenames:
            if name in _SKIP_FILES:
                continue
            source = Path(root) / name
            if source.is_symlink():
                continue
            try:
                raw = source.read_bytes()
            except OSError:
                continue
            (dst / rel / name).write_bytes(raw)
            files += 1
            total += len(raw)
    return files, total


def stage_runtime(runtime_dir: Path, cache_dir: Path | None = None) -> dict:
    """Create a sandbox-readable copy of the worker runtime (cached by lock hash).

    Returns {path, key, files, bytes, reused}. This is a functional workaround
    for hosts whose DLP/encryption filter serves ciphertext to sandboxed
    processes; it also shrinks what the worker can read to this copy alone.
    """
    runtime_dir = Path(runtime_dir)
    lock = runtime_dir / "package-lock.json"
    key_src = []
    for name in ("worker.mjs", "protocol.mjs", "sdk-adapter.mjs", "package.json", "package-lock.json"):
        path = runtime_dir / name
        if path.is_file():
            key_src.append(hashlib.sha256(path.read_bytes()).hexdigest())
    if lock.is_file():
        key_src.append(hashlib.sha256(lock.read_bytes()).hexdigest())
    key = hashlib.sha256("".join(key_src).encode()).hexdigest()[:16]
    base = Path(cache_dir) if cache_dir else Path(tempfile.gettempdir())
    dest = base / f"openspec-cline-rt-{key}"
    marker = dest / ".stage.json"
    if marker.is_file():
        try:
            meta = json.loads(marker.read_text(encoding="utf-8"))
            if meta.get("key") == key and (dest / "worker.mjs").is_file():
                return {**meta, "path": str(dest), "reused": True}
        except (OSError, json.JSONDecodeError):
            pass
    if dest.exists():
        shutil.rmtree(dest, ignore_errors=True)
    dest.mkdir(parents=True, exist_ok=True)
    files = total = 0
    for name in ("worker.mjs", "protocol.mjs", "sdk-adapter.mjs", "package.json", "package-lock.json"):
        src = runtime_dir / name
        if src.is_file():
            raw = src.read_bytes()
            (dest / name).write_bytes(raw)
            files += 1
            total += len(raw)
    node_modules = runtime_dir / "node_modules"
    if not node_modules.is_dir():
        raise NotEvaluated("runtime dependencies are not installed (run npm ci in runtime/cline)")
    f2, t2 = _copy_plain(node_modules, dest / "node_modules")
    files += f2
    total += t2
    meta = {"key": key, "files": files, "bytes": total, "reused": False}
    (dest / ".stage.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return {**meta, "path": str(dest)}
