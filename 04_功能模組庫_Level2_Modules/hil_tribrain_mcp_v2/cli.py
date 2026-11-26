"""
PHANToM Grid - PG-MOD-60-HIL-TRIBRAIN-MCP-V2
Level 4 Sovereign Master CLI Console.
Pure ASCII Compliant.
"""
import argparse
import json
from src.runner import HilTriBrainMcpV2Runner


def main() -> None:
    parser = argparse.ArgumentParser(description="PG-MOD-60-HIL-TRIBRAIN-MCP-V2 Master CLI")
    parser.add_argument(
        "--mode",
        choices=["nominal", "raw_register", "time_travel_rollback", "vram_mutex", "watchdog_clamp"],
        default="nominal",
    )
    parser.add_argument("--json", action="store_true", help="Output raw JSON")
    args = parser.parse_args()

    runner = HilTriBrainMcpV2Runner()
    payload = {}
    if args.mode == "raw_register":
        payload["attempt_raw_register_write"] = True
    elif args.mode == "time_travel_rollback":
        payload["hil_sensor_residual"] = 0.42
    elif args.mode == "vram_mutex":
        payload["inject_vlm_vram_conflict"] = True
    elif args.mode == "watchdog_clamp":
        payload["move_to_waypoint"] = {"x": 20.0, "y": 8.0, "max_vel": 35.0}
        payload["requested_torque_nm"] = 160.0

    res = runner.execute_hil_cycle(f"CLI-{args.mode.upper()}", payload)
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        print(
            f"[PG-MOD-60-HIL-TRIBRAIN-MCP-V2] Status={res['status']} | "
            f"Graph={res['shadow_sil_time_travel']['graph_status']} | "
            f"MCP={res['stateless_shm_mcp_v2']['mcp_status']} | "
            f"Bus={res['tri_timescale_brain']['fast_1000hz_rust_reflex']['fieldbus']} | "
            f"ZDR={res['residual_mb']:.2f}MB | Receipt={res['worm_receipt']}"
        )


if __name__ == "__main__":
    main()
