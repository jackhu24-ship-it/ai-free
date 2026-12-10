"""
PHANToM Grid - PG-MOD-57-FDE-HYBRID-QNX-NEXUS
Level 4 Sovereign Master CLI Console.
Pure ASCII Compliant.
"""
import argparse
import json
from src.runner import FdeHybridQnxNexusRunner


def main() -> None:
    parser = argparse.ArgumentParser(description="PG-MOD-57-FDE-HYBRID-QNX-NEXUS Master CLI")
    parser.add_argument("--mode", choices=["nominal", "qnx", "ember", "codetinder", "fde"], default="nominal")
    parser.add_argument("--json", action="store_true", help="Output raw JSON")
    args = parser.parse_args()

    runner = FdeHybridQnxNexusRunner()
    payload = {"cds_channel": "RCS", "baseline_tokens": 1500}
    if args.mode == "qnx":
        payload["inject_secpol_violation"] = True
    elif args.mode == "ember":
        payload["on_device_confidence"] = 0.82
    elif args.mode == "codetinder":
        payload["trigger_codetinder_swipe"] = True
        payload["codetinder_swipe"] = "SWIPE_RIGHT_APPROVE"
    elif args.mode == "fde":
        payload["cds_channel"] = "WHATSAPP"
        payload["fde_eval_score"] = 0.99

    res = runner.execute_nexus_cycle(f"CLI-{args.mode.upper()}", payload)
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        print(
            f"[PG-MOD-57-FDE-HYBRID-QNX-NEXUS] Status={res['status']} | "
            f"QNX={res['qnx_microkernel']['ipc_status']} | "
            f"Saved={res['hybrid_ember_router']['cost_savings_pct']}% | "
            f"Trust={res['earned_autonomy']['autonomy_level']} | "
            f"CDS={res['fde_evals_cds']['aws_cds_dispatch']['channel']} | "
            f"ZDR={res['residual_mb']:.2f}MB | Receipt={res['worm_receipt']}"
        )


if __name__ == "__main__":
    main()
