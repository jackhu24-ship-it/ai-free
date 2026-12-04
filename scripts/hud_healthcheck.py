#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PHANToM Grid :: 7-inch HUD health check (:9091)

Read-only probe for the 7-inch war-room HUD / autonomous nexus service.
Covers page availability, HEAD/GET consistency, telemetry payload sanity,
state-bus schema integrity and upstream connectivity.

Usage:
    python scripts/hud_healthcheck.py
    python scripts/hud_healthcheck.py --json
    python scripts/hud_healthcheck.py --base http://127.0.0.1:9091 --timeout 5

Exit code: 0 = all PASS, 1 = at least one FAIL.
"""

from __future__ import annotations

import argparse
import json
import os
import socket
import sqlite3
import sys
import time
import urllib.error
import urllib.request

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_BASE = "http://127.0.0.1:9091"
STATE_BUS_DB = os.path.join(
    os.path.expanduser("~"), "mirror_sandbox", "state_queue_daemon", "state_bus.db"
)
REQUIRED_TABLES = (
    "tasks",
    "state_snapshots",
    "worm_receipts",
    "distilled_skills",
    "hitl_gates",
    "cognitive_memory_vault",
)
PAGES = (
    "/hud",
    "/camera",
    "/chamber",
    "/cyber_eye",
    "/eye",
    "/hearing",
    "/hearing_lab",
    "/hearing_studio",
    "/diagram",
    "/diagram/tri_brain",
    "/3d_diagram",
    "/addon",
    "/arena_addon",
    "/flag",
    "/flag_emblem",
    "/emblem",
    "/api/hud_status",
    "/api/cognitive_memories",
    "/api/xiaomi_avatar",
    "/api/multilingual",
)
HEAD_SAMPLES = ("/hud", "/api/hud_status", "/api/xiaomi_avatar", "/diagram")
ASSET_SAMPLES = (
    "/assets/COMMANDER_XIAOMI_PORTRAIT.jpg",
    "/assets/cover_image.png",
    "/assets/xiaomi_hud_greeting.mp3",
)
TELEMETRY_KEYS = (
    "ollama_online",
    "rust_online",
    "vram_gb",
    "paid_calls_today",
    "daily_paid_cap",
    "active_brain",
    "live_clock",
)


def http(url: str, method: str = "GET", timeout: float = 5.0):
    """Return (status, headers, body_len, elapsed_ms) or raise."""
    req = urllib.request.Request(
        url, method=method, headers={"User-Agent": "PG-HUD-HealthCheck/1.0"}
    )
    start = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read()
            return resp.status, dict(resp.headers), len(body), (time.time() - start) * 1000
    except urllib.error.HTTPError as exc:
        return exc.code, dict(exc.headers or {}), 0, (time.time() - start) * 1000


def tcp_ok(host: str, port: int, timeout: float = 3.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


class Report:
    def __init__(self) -> None:
        self.items = []

    def add(self, name: str, ok: bool, detail: str) -> None:
        self.items.append({"check": name, "ok": bool(ok), "detail": detail})

    @property
    def failed(self):
        return [i for i in self.items if not i["ok"]]

    def as_dict(self, base: str, db_path: str) -> dict:
        return {
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
            "base": base,
            "state_bus_db": db_path,
            "passed": len(self.items) - len(self.failed),
            "failed": len(self.failed),
            "items": self.items,
        }


def check_pages(report: Report, base: str, timeout: float) -> None:
    bad = []
    for path in PAGES:
        try:
            status, _, size, _ = http(base + path, timeout=timeout)
        except Exception as exc:  # noqa: BLE001 - probe must never crash
            bad.append(f"{path} ({type(exc).__name__})")
            continue
        if status != 200 or size <= 0:
            bad.append(f"{path} (HTTP {status}, {size} B)")
    report.add(
        "hud.pages",
        not bad,
        f"{len(PAGES) - len(bad)}/{len(PAGES)} pages HTTP 200" if not bad else "; ".join(bad),
    )


def check_head(report: Report, base: str, timeout: float) -> None:
    bad = []
    for path in HEAD_SAMPLES:
        try:
            h_status, h_headers, h_len, _ = http(base + path, "HEAD", timeout)
            g_status, _, g_len, _ = http(base + path, "GET", timeout)
        except Exception as exc:  # noqa: BLE001
            bad.append(f"{path} ({type(exc).__name__})")
            continue
        declared = h_headers.get("Content-Length")
        if h_status != 200 or g_status != 200:
            bad.append(f"{path} (HEAD {h_status} / GET {g_status})")
        elif h_len != 0:
            bad.append(f"{path} (HEAD returned {h_len} B body)")
        elif declared is None or int(declared) != g_len:
            bad.append(f"{path} (Content-Length {declared} != GET {g_len})")
    report.add(
        "hud.head",
        not bad,
        f"{len(HEAD_SAMPLES)}/{len(HEAD_SAMPLES)} HEAD consistent with GET"
        if not bad
        else "; ".join(bad),
    )


def check_assets(report: Report, base: str, timeout: float) -> None:
    bad = []
    for path in ASSET_SAMPLES:
        try:
            status, headers, size, _ = http(base + path, timeout=timeout)
        except Exception as exc:  # noqa: BLE001
            bad.append(f"{path} ({type(exc).__name__})")
            continue
        ctype = headers.get("Content-Type", "")
        if status != 200 or size <= 0:
            bad.append(f"{path} (HTTP {status}, {size} B)")
        elif path.endswith(".jpg") and not ctype.startswith("image/jpeg"):
            bad.append(f"{path} (Content-Type {ctype})")
        elif path.endswith(".png") and not ctype.startswith("image/png"):
            bad.append(f"{path} (Content-Type {ctype})")
        elif path.endswith(".mp3") and not ctype.startswith("audio/"):
            bad.append(f"{path} (Content-Type {ctype})")
    report.add(
        "hud.assets",
        not bad,
        f"{len(ASSET_SAMPLES)}/{len(ASSET_SAMPLES)} assets served with correct MIME"
        if not bad
        else "; ".join(bad),
    )


def check_telemetry(report: Report, base: str, timeout: float) -> None:
    try:
        status, _, size, ms = http(base + "/api/hud_status", timeout=timeout)
        if status != 200:
            report.add("hud.telemetry", False, f"HTTP {status}")
            return
        with urllib.request.urlopen(base + "/api/hud_status", timeout=timeout) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    except Exception as exc:  # noqa: BLE001
        report.add("hud.telemetry", False, f"{type(exc).__name__}: {exc}")
        return

    missing = [k for k in TELEMETRY_KEYS if k not in payload]
    over_cap = False
    try:
        over_cap = int(payload.get("paid_calls_today", 0)) > int(
            payload.get("daily_paid_cap", 0)
        )
    except (TypeError, ValueError):
        over_cap = True

    detail = (
        f"brain={payload.get('active_brain')} | "
        f"paid={payload.get('paid_calls_today')}/{payload.get('daily_paid_cap')} | "
        f"vram={payload.get('vram_gb')} GB | rust={payload.get('rust_online')} | "
        f"ollama={payload.get('ollama_online')} | {ms:.0f} ms"
    )
    if missing:
        detail = f"missing keys: {', '.join(missing)} | " + detail
    if over_cap:
        detail = "paid calls exceed daily cap | " + detail
    report.add("hud.telemetry", not missing and not over_cap, detail)


def check_state_bus(report: Report, db_path: str) -> None:
    if not os.path.isfile(db_path):
        report.add("statebus.integrity", False, f"missing DB: {db_path}")
        report.add("statebus.schema", False, "missing DB")
        return

    try:
        con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True, timeout=5)
        try:
            integrity = con.execute("PRAGMA integrity_check").fetchone()[0]
            tables = [
                row[0]
                for row in con.execute("SELECT name FROM sqlite_master WHERE type='table'")
            ]
            counts = {}
            for name in REQUIRED_TABLES:
                if name in tables:
                    counts[name] = con.execute(
                        f'SELECT COUNT(*) FROM "{name}"'
                    ).fetchone()[0]
        finally:
            con.close()
    except Exception as exc:  # noqa: BLE001
        report.add("statebus.integrity", False, f"{type(exc).__name__}: {exc}")
        report.add("statebus.schema", False, "unreadable")
        return

    size_kb = os.path.getsize(db_path) / 1024.0
    report.add(
        "statebus.integrity",
        integrity == "ok",
        f"integrity={integrity} | {size_kb:.1f} KB",
    )
    missing = [t for t in REQUIRED_TABLES if t not in tables]
    report.add(
        "statebus.schema",
        not missing,
        f"{len(REQUIRED_TABLES) - len(missing)}/{len(REQUIRED_TABLES)} tables"
        + (f" | missing: {', '.join(missing)}" if missing else "")
        + f" | rows={sum(counts.values())}",
    )


def check_upstream(report: Report) -> None:
    telemetry = tcp_ok("127.0.0.1", 9090)
    report.add(
        "upstream.telemetry_9090", telemetry, "127.0.0.1:9090 reachable" if telemetry else "unreachable"
    )
    ollama = tcp_ok("127.0.0.1", 11434)
    report.add(
        "upstream.ollama_11434", ollama, "127.0.0.1:11434 reachable" if ollama else "unreachable"
    )


def check_ssot(report: Report) -> None:
    handoff = os.path.join(REPO_ROOT, "handoff.md")
    exists = os.path.isfile(handoff)
    size_kb = os.path.getsize(handoff) / 1024.0 if exists else 0.0
    report.add(
        "ssot.handoff_md",
        exists,
        f"{handoff} ({size_kb:.0f} KB)" if exists else f"missing: {handoff}",
    )


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="7-inch HUD (:9091) health check")
    parser.add_argument("--base", default=DEFAULT_BASE, help="HUD base URL")
    parser.add_argument("--timeout", type=float, default=5.0, help="per-request timeout (s)")
    parser.add_argument("--db", default=STATE_BUS_DB, help="state_bus.db path")
    parser.add_argument("--json", action="store_true", help="emit JSON instead of a table")
    args = parser.parse_args(argv)

    report = Report()
    check_pages(report, args.base, args.timeout)
    check_head(report, args.base, args.timeout)
    check_assets(report, args.base, args.timeout)
    check_telemetry(report, args.base, args.timeout)
    check_state_bus(report, args.db)
    check_upstream(report)
    check_ssot(report)

    if args.json:
        print(json.dumps(report.as_dict(args.base, args.db), ensure_ascii=False, indent=2))
    else:
        print("=" * 84)
        print(f" PHANToM Grid :: 7-inch HUD health check  {time.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f" target: {args.base}")
        print("=" * 84)
        for item in report.items:
            print(f" [{'PASS' if item['ok'] else 'FAIL'}] {item['check']:<24} {item['detail']}")
        print("-" * 84)
        total = len(report.items)
        passed = total - len(report.failed)
        verdict = "ALL PASS" if not report.failed else "ATTENTION REQUIRED"
        print(f" {passed}/{total} checks passed -> {verdict}")
        print("=" * 84)

    return 1 if report.failed else 0


if __name__ == "__main__":
    sys.exit(main())
