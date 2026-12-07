# -*- coding: utf-8 -*-
"""CrossDesk lane: direct-IP TCP probe + optional CLI doctor."""
import json
import socket
import subprocess
import time


def probe_tcp(host: str, port: int = 52888, timeout: float = 3.0) -> dict:
    t0 = time.perf_counter()
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            pass
        return {"reachable": True, "host": host, "port": int(port),
                "latency_ms": round((time.perf_counter() - t0) * 1000, 2)}
    except Exception as exc:
        return {"reachable": False, "host": host, "port": int(port),
                "error": type(exc).__name__, "detail": str(exc)[:120]}


def cli_doctor(package: str = "@chunkdash/crossdesk-cli", timeout: int = 150) -> dict:
    cmd = ["npx", "-y", package + "@latest", "doctor", "--json"]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, shell=True)
        raw = (proc.stdout or "").strip()
        start = raw.find("{")
        payload = json.loads(raw[start:]) if start >= 0 else {"raw": raw[:400]}
        return {"ok": proc.returncode == 0, "code": proc.returncode, "report": payload,
                "stderr": (proc.stderr or "").strip()[:200]}
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": "timeout", "timeout_s": timeout}
    except Exception as exc:
        return {"ok": False, "error": type(exc).__name__, "detail": str(exc)[:160]}
