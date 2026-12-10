"""
PHANToM Grid - PG-MOD-61-AGENT-FULLSTACK-NEXUS
Level 4 Sovereign Master CLI Console.
Pure ASCII Compliant.
"""
import argparse
import json
from src.runner import AgentFullstackNexusRunner


def main() -> None:
    parser = argparse.ArgumentParser(description="PG-MOD-61-AGENT-FULLSTACK-NEXUS Master CLI")
    parser.add_argument(
        "--mode",
        choices=["nominal", "lora_heal", "loop_trip", "over_torque", "vram_estop"],
        default="nominal",
    )
    parser.add_argument("--json", action="store_true", help="Output raw JSON")
    args = parser.parse_args()

    runner = AgentFullstackNexusRunner()
    payload = {}
    if args.mode == "lora_heal":
        payload["residual_error"] = 0.14
    elif args.mode == "loop_trip":
        payload["initial_loop_count"] = 4
    elif args.mode == "over_torque":
        payload["torque_nm"] = 125.0
    elif args.mode == "vram_estop":
        payload["vram_used_gb"] = 51.5

    res = runner.execute_fullstack_cycle(f"CLI-{args.mode.upper()}", payload)
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        print(
            f"[PG-MOD-61-AGENT-FULLSTACK-NEXUS] Status={res['status']} | "
            f"Damping={res['damping_scalar']}x | "
            f"ZDR={res['residual_mb']:.2f}MB"
        )


if __name__ == "__main__":
    main()
