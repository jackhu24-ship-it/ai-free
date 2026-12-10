#!/usr/bin/env python3
"""
PHANToM Grid :: Zero-Touch Telemetry Server & Dashboard Launcher
Starts port 9090 HTTP/SSE server, automatically opens browser dashboard,
and provides interactive Level 4 Master CLI.
"""

import os
import sys
import subprocess
from pathlib import Path

# Workspace Root
ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

def main():
    cli_path = ROOT / "04_功能模組庫_Level2_Modules" / "MOD_47_TELEMETRY_DASHBOARD" / "cli.py"
    if cli_path.exists():
        res = subprocess.run([sys.executable, str(cli_path)] + sys.argv[1:], cwd=str(ROOT))
        sys.exit(res.returncode)
    else:
        import webbrowser
        from src.engine.telemetry_hub import TelemetryHub, run_telemetry_server

        html_file = ROOT / "static" / "telemetry_dashboard.html"
        hub = TelemetryHub.get_instance()
        hub.start_daemon(interval_sec=0.05)
        try:
            run_telemetry_server(host="127.0.0.1", port=9090, html_path=str(html_file))
        except OSError:
            pass

        url = "http://127.0.0.1:9090/dashboard"
        webbrowser.open(url)
        print(f"[+] 🌐 視覺化看板: {url}")
        try:
            input("\n服務運行中，按 Enter 鍵返回...")
        except (KeyboardInterrupt, EOFError):
            pass

if __name__ == "__main__":
    main()
