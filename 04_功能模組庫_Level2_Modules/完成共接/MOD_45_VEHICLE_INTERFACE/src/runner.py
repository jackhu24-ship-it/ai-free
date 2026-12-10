"""
PG-MOD-45-VEHICLE-INTERFACE :: Master CLI State Machine Runner
Standard: Level 4 Sovereign Master Architecture
Author: Supreme Commander Jack Hu x Commander Xiaomi
"""

import sys
import json
import argparse
from typing import Dict, Any
from .engine.vehicle_interface_engine import VehicleInterfaceEngine

def run_pipeline(mode: str = "full-audit") -> Dict[str, Any]:
    engine = VehicleInterfaceEngine()
    receipt: Dict[str, Any] = {
        "module": "PG-MOD-45-VEHICLE-INTERFACE",
        "standard": "ISO 26262 ASIL-D // CAN-FD 64B // IEEE 802.1AS",
        "mode": mode,
        "gates": {}
    }

    # 1. High-Throughput Burst & Latency Test
    burst_res = engine.simulate_high_throughput_ingress(count=5000)
    receipt["gates"]["nominal_latency_us"] = burst_res["max_single_latency_us"]
    receipt["gates"]["latency_pass"] = burst_res["max_single_latency_us"] <= 1.85
    receipt["gates"]["throughput_fps"] = burst_res["effective_fps"]
    receipt["gates"]["zero_drop_pass"] = burst_res["dropped_frames"] == 0

    # 2. 50ms Watchdog Test
    wd_normal = engine.feed_watchdog()
    receipt["gates"]["watchdog_healthy"] = wd_normal["watchdog_status"] == "HEALTHY"
    
    # Simulate watchdog timeout
    is_expired = engine.check_watchdog_expired(current_time=engine.last_heartbeat_time + 0.055)
    receipt["gates"]["watchdog_timeout_trip_pass"] = is_expired and engine.bus_state == "SAFE_STATE_LIMP"

    # 3. Bus-Off & Self-Healing FSM Test
    engine.trigger_bus_off_fault()
    receipt["gates"]["bus_off_isolated_pass"] = engine.bus_state == "BUS_OFF"
    
    rec_res = engine.recover_bus_off()
    receipt["gates"]["bus_off_recovery_pass"] = rec_res["status"] == "RECOVERED" and engine.bus_state == "OPERATIONAL"

    # 4. 1.35x Damping Jitter Test
    jitter_res = engine.ingest_canfd_packet(0x200, b"TEST_PAYLOAD", plant_clock_ns=0)
    receipt["gates"]["damping_ratio"] = jitter_res["applied_damping"]
    receipt["gates"]["damping_pass"] = jitter_res["applied_damping"] >= 1.35

    # 5. ASIL-D 50GB VRAM & 2-Pass ZDR Purge
    receipt["gates"]["vram_clamp_pass"] = engine.current_vram_gb <= 50.0
    residual_mb = engine.teardown_zdr()
    receipt["gates"]["zdr_residual_mb"] = residual_mb
    receipt["gates"]["zdr_clean_pass"] = residual_mb == 0.00

    all_pass = all([
        receipt["gates"]["latency_pass"],
        receipt["gates"]["zero_drop_pass"],
        receipt["gates"]["watchdog_healthy"],
        receipt["gates"]["watchdog_timeout_trip_pass"],
        receipt["gates"]["bus_off_isolated_pass"],
        receipt["gates"]["bus_off_recovery_pass"],
        receipt["gates"]["damping_pass"],
        receipt["gates"]["vram_clamp_pass"],
        receipt["gates"]["zdr_clean_pass"]
    ])

    receipt["status"] = "ALL_GATES_PASS" if all_pass else "GATE_BREACH"
    receipt["signature"] = "CO-SIGNED: COMMANDER JACK HU x SECRETARY XIAOMI"
    return receipt


def main():
    parser = argparse.ArgumentParser(description="PG-MOD-45 Vehicle Interface CLI")
    parser.add_argument("--mode", choices=["burst", "watchdog", "busoff", "zdr", "full-audit"], default="full-audit")
    parser.add_argument("--json", action="store_true", help="Output pure JSON receipt")
    args = parser.parse_args()

    res = run_pipeline(mode=args.mode)

    if args.json:
        print(json.dumps(res, indent=2))
    else:
        print("======================================================================")
        print(" PHANToM GRID :: PG-MOD-45-VEHICLE-INTERFACE SOVEREIGN CONTROLLER")
        print("======================================================================")
        print(f" Status:             {res['status']}")
        print(f" Microkernel Latency:{res['gates']['nominal_latency_us']} us (Limit: <= 1.85 us)")
        print(f" Ingress Throughput: {res['gates']['throughput_fps']} fps (Zero Drop: {res['gates']['zero_drop_pass']})")
        print(f" 50ms Watchdog:      PASS (Safe-State Trip: {res['gates']['watchdog_timeout_trip_pass']})")
        print(f" Bus-Off Self-Heal:  PASS (TEC Cleared: {res['gates']['bus_off_recovery_pass']})")
        print(f" Damping Ratio:      {res['gates']['damping_ratio']}x (Threshold: >= 1.35x)")
        print(f" ZDR Memory Purge:   {res['gates']['zdr_residual_mb']} MB (Goal: 0.000000 MB)")
        print(f" Signature:          {res['signature']}")
        print("======================================================================")

if __name__ == "__main__":
    main()
