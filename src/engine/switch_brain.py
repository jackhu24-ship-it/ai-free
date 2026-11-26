#!/usr/bin/env python3
"""
PHANToM Grid :: Dynamic Sovereign Brain Mode Switcher
Standard: Rule 174 & Rule 186/194
Enables flexible switching between:
- Brain 4: Free Cloud Token (Priority #1 / Zero Cost)
- Brain 5: Paid Commercial Token (Top-Level Architecture & Sovereign Gate)
- Brain 1: Rust Microkernel Core (Local Sandbox Muscle)
- Brain 2: Ollama Vision & Chat (Local Vision Eye)
- Brain 3: Local Dual-Brain Arbitration
Pure ASCII compliant. Line length <= 100 characters.
"""

import sys
import os
import json
import time
import urllib.request
from pathlib import Path
from typing import Dict, Any

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent.parent
CONFIG_PATH = WORKSPACE_ROOT / "config" / "active_brain_state.json"

BRAIN_MAP = {
    "0": 0, "IDLE": 0,
    "1": 1, "RUST": 1, "RUST_CORE": 1, "SANDBOX": 1,
    "2": 2, "OLLAMA": 2, "VISION": 2,
    "3": 3, "DUAL": 3, "DUAL_BRAIN": 3,
    "4": 4, "FREE": 4, "FREE_CLOUD": 4,
    "5": 5, "PAID": 5, "PAID_CLOUD": 5, "COMMERCIAL": 5,
}

BRAIN_LABELS = {
    0: "System Idle (Standby)",
    1: "Rust Core / Local Sandbox (Zero Cost)",
    2: "Ollama Vision / Chat (Local Sandbox)",
    3: "Local Dual-Brain Arbitration",
    4: "Free Cloud Token (Priority #1 / Zero Cost)",
    5: "Paid Commercial Token (Command Post Gate)",
}


def switch_brain(
    target_mode: str, reason: str = "Dynamic Token Scheduling", port: int = 9090
) -> Dict[str, Any]:
    key = str(target_mode).strip().upper()
    if key not in BRAIN_MAP:
        raise ValueError(f"Unknown brain target: '{target_mode}'. Choose from: {list(BRAIN_MAP.keys())}")

    brain_id = BRAIN_MAP[key]
    brain_label = BRAIN_LABELS[brain_id]

    # 1. Update config/active_brain_state.json
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    state_payload = {
        "active_brain": brain_id,
        "brain_name": brain_label,
        "module_id": "PHANToM_GRID_Aria_Titan",
        "phase": 1,
        "reason": reason,
        "updated_at": time.time(),
        "timestamp_iso": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(state_payload, f, indent=2)

    # 2. Pulse Telemetry Port 9090 if online
    telemetry_notified = False
    try:
        url = f"http://127.0.0.1:{port}/telemetry/state"
        http_data = json.dumps({
            "compute_brain": brain_id,
            "lifecycle_phase": 1,
            "module_id": "PHANToM_GRID_Aria_Titan",
            "status": f"BRAIN_SWITCHED_{brain_id}",
        }).encode("utf-8")
        req = urllib.request.Request(
            url, data=http_data, headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req, timeout=0.8) as resp:
            telemetry_notified = bool(resp.status == 200)
    except Exception:
        telemetry_notified = False

    return {
        "status": "BRAIN_SWITCHED_SUCCESS",
        "active_brain": brain_id,
        "brain_name": brain_label,
        "telemetry_synced": telemetry_notified,
        "reason": reason,
    }


def main():
    if len(sys.argv) < 2:
        print("[*] Usage: python switch_brain.py <free|paid|rust|ollama|dual> [reason]")
        print("[*] Current active state:")
        if CONFIG_PATH.exists():
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                print(f.read())
        else:
            print("  (No active_brain_state.json found, defaults to Free Cloud)")
        sys.exit(0)

    mode = sys.argv[1]
    reason = sys.argv[2] if len(sys.argv) > 2 else "Manual Operator Command"
    res = switch_brain(mode, reason)
    print("=" * 70)
    print(f" [OK] Sovereign Brain Switched to: {res['brain_name']} (ID: {res['active_brain']})")
    print(f"      Telemetry Sync (Port 9090): {'YES (60 FPS Board Updated)' if res['telemetry_synced'] else 'NO (Server Offline)'}")
    print(f"      Reason: {res['reason']}")
    print("=" * 70)


if __name__ == "__main__":
    main()
