"""通用沙盒策略執行器（行程級策略，非真正隔離；真正隔離靠容器/Vultr 環境）。"""
import os
import subprocess
import time
from dataclasses import dataclass, field
from pathlib import PurePath

SAFE_ENV_KEYS = ("PATH", "SYSTEMROOT", "TEMP", "TMP", "LANG")


@dataclass(frozen=True)
class SandboxPolicy:
    allowed: frozenset = field(default_factory=frozenset)  # argv[0] 基名（小寫、去 .exe）
    timeout_s: float = 10.0
    max_output_bytes: int = 64 * 1024


@dataclass
class SandboxResult:
    status: str  # DONE / DENIED / TIMEOUT
    exit_code: int | None = None
    stdout: str = ""
    truncated: bool = False
    elapsed_s: float = 0.0
    reason: str = ""


def _base(cmd: str) -> str:
    n = PurePath(cmd).name.lower()
    return n[:-4] if n.endswith(".exe") else n


def run_sandboxed(argv: list[str], policy: SandboxPolicy) -> SandboxResult:
    if not argv or not isinstance(argv, list) or not all(isinstance(a, str) for a in argv):
        return SandboxResult("DENIED", reason="invalid_argv")
    if _base(argv[0]) not in policy.allowed:
        return SandboxResult("DENIED", reason="not_allowlisted")
    env = {k: v for k, v in os.environ.items() if k in SAFE_ENV_KEYS}
    t0 = time.perf_counter()
    try:
        p = subprocess.run(argv, shell=False, capture_output=True, env=env,
                           timeout=policy.timeout_s)
    except subprocess.TimeoutExpired:
        return SandboxResult("TIMEOUT", elapsed_s=time.perf_counter() - t0, reason="timeout")
    except OSError as e:
        return SandboxResult("DENIED", reason=f"os_error:{type(e).__name__}")
    raw = p.stdout
    trunc = len(raw) > policy.max_output_bytes
    return SandboxResult("DONE", p.returncode, raw[: policy.max_output_bytes].decode("utf-8", "replace"),
                         trunc, time.perf_counter() - t0)
