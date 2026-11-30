"""Controlled test execution for applied candidates.

Tests run inside an OS sandbox with network denied by default and writes
confined to the worktree. If no OS sandbox is available, the result is reported
as NOT EVALUATED for the isolation dimension (the test itself may still run, but
we never claim strong isolation).
"""

from __future__ import annotations

import re
import time
from pathlib import Path

from .audit import sha256_text
from .errors import NotEvaluated
from .sandbox import Sandbox, SandboxSpec, probe, readable_under_sandbox
from . import docker as DOCKER

MAX_LOG = 256 * 1024


def run(command: str, cwd: Path, *, timeout: int = 1800, sandbox_mode: str = "auto",
        allow_network: bool = False, extra_write: tuple[Path, ...] = (),
        image: str | None = None) -> dict:
    cwd = Path(cwd)
    if sandbox_mode == "docker":
        return _run_docker(command, cwd, timeout, allow_network, image)
    spec = SandboxSpec(allow_network=allow_network,
                       write_roots=(cwd, *extra_write),
                       read_deny=(Path.home() / ".zcode", Path.home() / ".ssh"),
                       backend="auto" if sandbox_mode == "auto" else "sandbox-exec")
    info = probe(spec.backend)
    if sandbox_mode == "off" or not info["available"]:
        return _run_plain(command, cwd, timeout, isolation={
            "enforced": False, "mechanism": "none",
            "note": "test ran WITHOUT OS isolation; isolation dimension NOT EVALUATED",
        })
    probe_file = cwd / ".openspec-sandbox-probe.py"
    try:
        probe_file.write_text("PROBE = 1\n", encoding="utf-8")
        readability = readable_under_sandbox(spec, cwd, "python", [probe_file])
    finally:
        if probe_file.exists():
            probe_file.unlink()
    if not readability["ok"]:
        return _run_plain(command, cwd, timeout, isolation={
            "enforced": False, "mechanism": "none",
            "reason": "host security agent blocks sandboxed file reads; isolation NOT EVALUATED",
            "read_probe": readability,
        })
    box = Sandbox(spec, cwd)
    with box:
        started = time.time()
        try:
            proc = box.run(["bash", "-lc", command], timeout=timeout,
                           cwd=str(cwd), env={"PATH": "/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin",
                                              "HOME": str(cwd)})
        except Exception as exc:  # subprocess.TimeoutExpired and friends
            return {"status": "NE", "reason": f"test runner failed: {type(exc).__name__}",
                    "isolation": box.info}
        return _shape(proc, command, cwd, started, box.info)


def _run_docker(command: str, cwd: Path, timeout: int, allow_network: bool,
                image: str | None) -> dict:
    import time as _time
    info = DOCKER.probe()
    isolation = {"enforced": bool(info.get("available")), "mechanism": "docker",
                 "network": "bridge" if allow_network else "none",
                 "host_mounts": False, "server": info.get("server")}
    if not info.get("available"):
        isolation["enforced"] = False
        isolation["reason"] = info.get("reason")
        return {"status": "NE", "reason": f"docker unavailable: {info.get('reason')}",
                "isolation": isolation}
    base = image or DOCKER.TEST_BASE
    try:
        built = DOCKER.build_test_image(cwd, base=base)
    except Exception as exc:  # noqa: BLE001 - surface as NE, never PASS
        isolation["reason"] = f"test image build failed: {type(exc).__name__}"
        return {"status": "NE", "reason": isolation["reason"], "isolation": isolation}
    isolation.update({"image": built["image"], "base": base, "image_built": built.get("built")})
    argv = DOCKER.test_argv(built["image"], command, network=allow_network)
    started = _time.time()
    try:
        proc = DOCKER.run(argv, timeout=timeout)
    except Exception as exc:  # noqa: BLE001
        return {"status": "NE", "reason": f"test runner failed: {type(exc).__name__}",
                "isolation": isolation}
    return _shape(proc, command, cwd, started, isolation)


def _run_plain(command: str, cwd: Path, timeout: int, isolation: dict) -> dict:
    import subprocess
    started = time.time()
    try:
        proc = subprocess.run(["bash", "-lc", command], cwd=str(cwd), capture_output=True,
                              text=True, timeout=timeout)
    except Exception as exc:
        return {"status": "NE", "reason": f"test runner failed: {type(exc).__name__}",
                "isolation": isolation}
    return _shape(proc, command, cwd, started, isolation)


def _shape(proc, command: str, cwd: Path, started: float, isolation: dict) -> dict:
    output = (proc.stdout or "") + (proc.stderr or "")
    if len(output) > MAX_LOG:
        output = output[:MAX_LOG] + "\n<truncated>\n"
    counts = {}
    for label, pattern in (("passed", r"(\d+)\s+passed"), ("failed", r"(\d+)\s+failed"),
                           ("tests", r"Ran (\d+) tests"), ("ok", r"\bOK\b")):
        match = re.search(pattern, output)
        if match:
            counts[label] = match.group(1) if match.groups() else True
    return {
        "status": "PASS" if proc.returncode == 0 else "FAIL",
        "exit_code": proc.returncode,
        "command": command,
        "cwd": str(cwd),
        "duration_s": round(time.time() - started, 3),
        "counts": counts,
        "output_sha256": sha256_text(output),
        "output": output,
        "isolation": isolation,
    }
