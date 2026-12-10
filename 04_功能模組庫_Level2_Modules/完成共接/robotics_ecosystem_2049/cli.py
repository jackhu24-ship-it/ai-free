"""
PHANToM Grid - PG-MOD-62-ROBOTICS-ECOSYSTEM-2049
Level 4 Sovereign Master CLI Console.
Pure ASCII Compliant.
"""
import argparse
import json
from src.runner import RoboticsEcosystem2049Runner


def main() -> None:
    parser = argparse.ArgumentParser(description="PG-MOD-62-ROBOTICS-ECOSYSTEM-2049 Master CLI")
    parser.add_argument(
        "--mode",
        choices=["nominal", "custom_silicon", "bare_metal", "phm_wear", "safety_cutoff"],
        default="nominal",
    )
    parser.add_argument("--json", action="store_true", help="Output raw JSON")
    args = parser.parse_args()

    runner = RoboticsEcosystem2049Runner()
    payload = {}
    if args.mode == "custom_silicon":
        payload["heavy_custom_silicon_rd"] = True
    elif args.mode == "bare_metal":
        payload["bare_metal_unintegrated_sale"] = True
    elif args.mode == "phm_wear":
        payload["joint_wear_index"] = 0.24
    elif args.mode == "safety_cutoff":
        payload["unauthorized_remote_control"] = True

    res = runner.execute_ecosystem_cycle(f"CLI-{args.mode.upper()}", payload)
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        print(
            f"[PG-MOD-62-ROBOTICS-ECOSYSTEM-2049] Status={res['status']} | "
            f"Damping={res['damping_scalar']}x | ZDR={res['residual_mb']:.2f}MB"
        )


if __name__ == "__main__":
    main()
