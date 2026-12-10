"""
PHANToM Grid - PG-MOD-63-NEXUS-FIVE-PILLAR-FUSION
Level 4 Sovereign Master CLI Console.
Pure ASCII Compliant.
"""
import argparse
import json
from src.runner import NexusFivePillarFusionRunner


def main() -> None:
    parser = argparse.ArgumentParser(description="PG-MOD-63-NEXUS-FIVE-PILLAR-FUSION Master CLI")
    parser.add_argument(
        "--mode",
        choices=["nominal", "lora_value_proof", "b2b_gouging", "mcp_snoop", "loop_break"],
        default="nominal",
    )
    parser.add_argument("--json", action="store_true", help="Output raw JSON")
    args = parser.parse_args()

    runner = NexusFivePillarFusionRunner()
    payload = {}
    if args.mode == "lora_value_proof":
        payload["residual_error"] = 0.14
    elif args.mode == "b2b_gouging":
        payload["vendor_bot_ask_usdc"] = 450.0
        payload["mandate_cap_usdc"] = 150.0
    elif args.mode == "mcp_snoop":
        payload["attempt_cross_server_snoop"] = True
    elif args.mode == "loop_break":
        payload["loop_count"] = 5

    res = runner.execute_five_pillar_cycle(f"CLI-{args.mode.upper()}", payload)
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        print(
            f"[PG-MOD-63-NEXUS-FIVE-PILLAR-FUSION] Status={res['status']} | "
            f"Damping={res['damping_scalar']}x | ZDR={res['residual_mb']:.2f}MB"
        )


if __name__ == "__main__":
    main()
