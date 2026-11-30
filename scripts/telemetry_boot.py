#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANToM GRID :: 7 吋遙測中樞點火器 (Telemetry Hub Boot)
================================================================================
Rule 192：背景守護線程點火、瀏覽器自動彈出、主線程常駐不閃退。

用法
  python scripts/telemetry_boot.py            # 點火並開瀏覽器
  python scripts/telemetry_boot.py --no-open  # 只點火不開瀏覽器
"""

from __future__ import annotations

import argparse
import sys
import threading
import time
import webbrowser
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.engine.telemetry_hub import run_telemetry_server  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser(description="Boot PHANToM Grid telemetry hub :9090")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=9090)
    ap.add_argument("--no-open", action="store_true")
    args = ap.parse_args()

    try:
        server = run_telemetry_server(host=args.host, port=args.port)
    except OSError as e:
        print(f"[!] 埠 {args.port} 已被佔用或無法綁定：{e}")
        return 2

    url = f"http://{args.host}:{args.port}/"
    print("=" * 68)
    print(" PHANToM GRID :: TELEMETRY HUB ONLINE")
    print(f" 看板   : {url}")
    print(f" 狀態   : {url}telemetry/state")
    print(f" 串流   : {url}telemetry/stream (SSE)")
    print(" 按 Ctrl+C 收工")
    print("=" * 68)

    if not args.no_open:
        try:
            webbrowser.open(url)
        except Exception:
            pass

    try:
        while True:
            time.sleep(1.0)
    except KeyboardInterrupt:
        print("\n[*] 收工，關閉遙測中樞…")
        try:
            server.shutdown()
        except Exception:
            pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
