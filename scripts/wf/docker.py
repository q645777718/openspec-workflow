"""Docker isolation backend.

Why images instead of bind mounts: on hosts with a transparent-encryption/DLP
agent, bind-mounted files are presented to the container with the encrypted
size (e.g. 8192 bytes) or ciphertext, which corrupts JSON/JS/Python modules. The
controller therefore streams a tar built by its own (trusted) process directly
into ``docker build``; the image then contains correctly sized plaintext files.

Worker containers mount nothing from the host, run read-only, drop all
capabilities, and only get an API key via ``-e NAME`` (value taken from the
client environment, never from argv). Test containers also mount nothing, run
with ``--network=none`` by default, and are ephemeral.
"""

from __future__ import annotations

import io
import json
import os
import shutil
import subprocess
import tarfile
from pathlib import Path

from .audit import sha256_bytes
from .errors import Blocked, NotEvaluated

WORKER_BASE = "node:22-slim"
TEST_BASE = "python:3.12-slim"
API_KEY_ENV = "OPENSPEC_MODEL_API_KEY"
_SKIP_DIRS = {".bin", ".cache", ".git", "__pycache__", ".pytest_cache", ".mypy_cache"}
_SKIP_FILES = {".DS_Store", ".package-lock.json"}


def docker_exe() -> str | None:
    found = shutil.which("docker")
    if found:
        return found
    candidate = Path.home() / ".docker" / "bin" / "docker"
    if candidate.is_file():
        return str(candidate)
    for path in ("/usr/local/bin/docker", "/opt/homebrew/bin/docker"):
        if Path(path).is_file():
            return path
    return None


def probe() -> dict:
    exe = docker_exe()
    if not exe:
        return {"available": False, "enforced": False, "mechanism": "docker",
                "reason": "docker CLI not found"}
    try:
        proc = subprocess.run([exe, "info", "--format", "{{.ServerVersion}}"],
                              capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"available": False, "enforced": False, "mechanism": "docker",
                "reason": f"docker daemon unreachable: {type(exc).__name__}"}
    if proc.returncode != 0:
        return {"available": False, "enforced": False, "mechanism": "docker",
                "reason": (proc.stderr or proc.stdout).strip()[:200]}
    return {"available": True, "enforced": True, "mechanism": "docker",
            "server": proc.stdout.strip(), "exe": exe}


def _add(tar: tarfile.TarFile, name: str, data: bytes) -> None:
    info = tarfile.TarInfo(name)
    info.size = len(data)
    info.mode = 0o644
    tar.addfile(info, io.BytesIO(data))


def _walk(entries: list[tuple[str, bytes]], base: Path, prefix: str,
          skip_files: set[str] = _SKIP_FILES) -> None:
    for root, dirnames, filenames in os.walk(base):
        dirnames[:] = sorted(d for d in dirnames if d not in _SKIP_DIRS)
        rel = Path(root).relative_to(base)
        for name in sorted(filenames):
            if name in skip_files:
                continue
            source = Path(root) / name
            if source.is_symlink() or not source.is_file():
                continue
            arc = "/".join(p for p in (prefix, (rel / name).as_posix()) if p and p != ".")
            try:
                entries.append((arc, source.read_bytes()))
            except OSError:
                continue


def _build(tag: str, entries: list[tuple[str, bytes]], timeout: int = 900) -> dict:
    exe = docker_exe()
    if not exe:
        raise Blocked("docker CLI not found")
    env = dict(os.environ)
    proc = subprocess.Popen([exe, "build", "-q", "-t", tag, "-"], stdin=subprocess.PIPE,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
    try:
        with tarfile.open(fileobj=proc.stdin, mode="w|") as tar:
            for name, data in entries:
                _add(tar, name, data)
    finally:
        try:
            proc.stdin.close()
        except OSError:
            pass
        proc.stdin = None
    try:
        out, err = proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        proc.kill()
        raise NotEvaluated(f"docker build timed out after {timeout}s")
    if proc.returncode != 0:
        raise NotEvaluated(f"docker build failed: {(err or out).decode('utf-8', 'replace')[-300:]}")
    return {"image": tag, "image_id": out.decode().strip()[:80],
            "files": len(entries), "bytes": sum(len(d) for _, d in entries)}


def _image_exists(tag: str) -> bool:
    exe = docker_exe()
    if not exe:
        return False
    proc = subprocess.run([exe, "image", "inspect", tag], capture_output=True, text=True, timeout=30)
    return proc.returncode == 0


def ensure_worker_image(runtime_dir: Path, force: bool = False) -> dict:
    runtime_dir = Path(runtime_dir)
    info = probe()
    if not info["available"]:
        raise Blocked(f"docker is not available: {info.get('reason')}")
    parts = []
    for name in ("worker.mjs", "protocol.mjs", "sdk-adapter.mjs", "package.json", "package-lock.json"):
        path = runtime_dir / name
        if path.is_file():
            parts.append(sha256_bytes(path.read_bytes()))
    key = sha256_bytes("".join(parts).encode())[:12]
    tag = f"openspec-cline-worker:{key}"
    if not force and _image_exists(tag):
        return {**info, "image": tag, "key": key, "built": False}
    entries: list[tuple[str, bytes]] = [
        ("Dockerfile", f"FROM {WORKER_BASE}\nWORKDIR /app\nCOPY . /app\n".encode()),
    ]
    for name in ("worker.mjs", "protocol.mjs", "sdk-adapter.mjs", "package.json", "package-lock.json"):
        path = runtime_dir / name
        if path.is_file():
            entries.append((name, path.read_bytes()))
    node_modules = runtime_dir / "node_modules"
    if not node_modules.is_dir():
        raise NotEvaluated("runtime dependencies are not installed (run npm ci in runtime/cline)")
    _walk(entries, node_modules, "node_modules")
    result = _build(tag, entries)
    return {**info, **result, "key": key, "built": True}


def build_test_image(worktree: Path, base: str = TEST_BASE, force: bool = False) -> dict:
    worktree = Path(worktree)
    info = probe()
    if not info["available"]:
        raise Blocked(f"docker is not available: {info.get('reason')}")
    entries: list[tuple[str, bytes]] = [
        ("Dockerfile", f"FROM {base}\nWORKDIR /work\nCOPY . /work\n".encode()),
    ]
    _walk(entries, worktree, "")
    digest = sha256_bytes(json.dumps([[n, sha256_bytes(d)] for n, d in entries], sort_keys=True).encode())
    tag = f"openspec-test:{digest[:12]}"
    if not force and _image_exists(tag):
        return {**info, "image": tag, "key": digest[:12], "built": False, "base": base}
    result = _build(tag, entries)
    return {**info, **result, "key": digest[:12], "built": True, "base": base}


def worker_argv(image: str, network: str = "bridge") -> list[str]:
    exe = docker_exe() or "docker"
    return [
        exe, "run", "--rm", "-i", f"--network={network}",
        "--read-only", "--tmpfs", "/tmp:rw,noexec,nosuid,size=64m",
        "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
        "--pids-limit", "256", "--memory", "1g", "--cpus", "1",
        "--user", "1000:1000", "-e", "HOME=/tmp", "-e", API_KEY_ENV,
        image, "node", "worker.mjs",
    ]


def test_argv(image: str, command: str, *, network: bool = False,
              uid: int | None = None, gid: int | None = None) -> list[str]:
    exe = docker_exe() or "docker"
    user = f"{uid if uid is not None else os.getuid()}:{gid if gid is not None else os.getgid()}"
    return [
        exe, "run", "--rm", f"--network={'bridge' if network else 'none'}",
        "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
        "--pids-limit", "512", "--memory", "2g", "--cpus", "2",
        "--user", user, "-e", "HOME=/tmp", "-e", "PYTHONDONTWRITEBYTECODE=1",
        image, "bash", "-lc", command,
    ]


def run(argv: list[str], *, input: str | None = None, env: dict | None = None,
        timeout: int = 900, cwd: str | Path | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(argv, input=input, env=env, timeout=timeout, cwd=cwd,
                          capture_output=True, text=True)


def describe(isolation: dict) -> str:
    if not isolation.get("enforced"):
        return f"docker: {isolation.get('reason') or 'NOT EVALUATED'}"
    return (f"docker image={isolation.get('image')} network={isolation.get('network')} "
            f"rootfs={isolation.get('rootfs', 'ephemeral')}")
