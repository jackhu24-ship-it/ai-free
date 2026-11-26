#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANToM Grid :: Zero-Touch Real-Time Telemetry Pulse Dispatcher
Used by Xiaomi, runners, or CLI to pulse 7-inch dashboard (Port 9090) in real time.
"""

import sys
import json
import argparse
import urllib.request

TELEMETRY_EVENT_URL = "http://127.0.0.1:9090/telemetry/event"


def send_pulse(
    phase: int = 1,
    module_id: str = "PHANToM_GRID_Core",
    brain: int = 4,
    vram_mb: int = 1280,
    status: str = "ACTIVE",
    timeout: float = 0.5,
) -> bool:
    payload = {
        "lifecycle_phase": phase,
        "module_id": module_id,
        "compute_brain": brain,
        "vram_used_mb": vram_mb,
        "status": status,
    }
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        TELEMETRY_EVENT_URL,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status == 200
    except Exception as e:
        return False


def main():
    parser = argparse.ArgumentParser(description="PHANToM Grid Telemetry Pulse CLI")
    parser.add_argument("--phase", type=str, default="1", help="1=Ingress, 2=Staging, 3=Compute, 4=Governance")
    parser.add_argument("--module", type=str, default="PHANToM_GRID_Core", help="Module ID")
    parser.add_argument("--brain", type=str, default=None, help="Brain code (0=Idle, 1=Rust, 2=Ollama, 3=Dual, 4=Free, 5=Paid)")
    parser.add_argument("--action", type=str, default=None, choices=["cloud_reason", "sandbox_test", "zdr_wipe"], help="Macro workflow preset")
    parser.add_argument("--vram", type=int, default=1280, help="Simulated VRAM in MB")
    parser.add_argument("--status", type=str, default="ACTIVE", help="Status string")

    args = parser.parse_args()

    phase_map = {"INGRESS": 1, "STAGING": 2, "COMPUTE": 3, "GOVERNANCE": 4}
    try:
        phase_val = int(args.phase)
    except ValueError:
        phase_val = phase_map.get(args.phase.upper(), 1)

    brain_map = {"IDLE": 0, "RUST": 1, "OLLAMA": 2, "DUAL": 3, "FREE": 4, "PAID": 5}
    if args.action == "sandbox_test":
        phase_val = 3
        brain_val = 1  # Mandatory Rust Core / Sandbox
        status_val = "RUST_CORE_SANDBOX_TEST"
    elif args.action == "cloud_reason":
        phase_val = 2
        brain_val = 5  # Sovereign Cloud Reasoning
        status_val = "CLOUD_SOVEREIGN_REASONING"
    elif args.action == "zdr_wipe":
        phase_val = 4
        brain_val = 4  # Free Cloud Active Standby (Rule 189/190)
        args.vram = 0
        status_val = "GOVERNANCE_ZDR_PURGE"
    else:
        if args.brain is not None:
            try:
                brain_val = int(args.brain)
            except ValueError:
                brain_val = brain_map.get(args.brain.upper(), 4)
        else:
            brain_val = 4
        status_val = args.status

    ok = send_pulse(
        phase=phase_val,
        module_id=args.module,
        brain=brain_val,
        vram_mb=args.vram,
        status=status_val,
    )
    if ok:
        print(f"[+] ⚡ Telemetry pulse sent successfully! [Phase: {phase_val}, Module: {args.module}, Brain: {brain_val}]")
    else:
        print("[-] ⚠️ Failed to send telemetry pulse to 127.0.0.1:9090 (Server offline or busy)")


if __name__ == "__main__":
    main()
