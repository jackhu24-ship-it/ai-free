"""
PHANToM Grid - PG-MOD-58-KK2049-SUPER-INDIVIDUAL
Level 4 Sovereign Master CLI Console.
Pure ASCII Compliant.
"""
import argparse
import json
from src.runner import Kk2049SuperIndividualRunner


def main() -> None:
    parser = argparse.ArgumentParser(description="PG-MOD-58-KK2049-SUPER-INDIVIDUAL Master CLI")
    parser.add_argument(
        "--mode",
        choices=["nominal", "reflexion", "hitl", "bot2bot", "dag_loop"],
        default="nominal",
    )
    parser.add_argument("--json", action="store_true", help="Output raw JSON")
    args = parser.parse_args()

    runner = Kk2049SuperIndividualRunner()
    payload = {"collaboration_mode": "HIERARCHICAL_SUPERVISOR"}
    if args.mode == "reflexion":
        payload["inject_tool_failure"] = True
    elif args.mode == "hitl":
        payload["action_type"] = "TRANSFER_FUNDS"
    elif args.mode == "bot2bot":
        payload["collaboration_mode"] = "DECENTRALIZED_BOT_TO_BOT"
    elif args.mode == "dag_loop":
        payload["loop_count"] = 5

    res = runner.execute_super_individual_cycle(f"CLI-{args.mode.upper()}", payload)
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        print(
            f"[PG-MOD-58-KK2049-SUPER-INDIVIDUAL] Status={res['status']} | "
            f"Plan={res['tier1_four_core_modules']['planning']['reflexion_status']} | "
            f"Mode={res['tier2_multi_agent_topologies']['active_topology']} | "
            f"Route={res['tier3_systems_engineering']['hybrid_routing']['route_target']} | "
            f"ZDR={res['residual_mb']:.2f}MB | Receipt={res['worm_receipt']}"
        )


if __name__ == "__main__":
    main()
