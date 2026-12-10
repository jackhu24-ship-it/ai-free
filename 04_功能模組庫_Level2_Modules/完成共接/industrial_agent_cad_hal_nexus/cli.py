"""
PHANToM Grid - PG-MOD-59-INDUSTRIAL-AGENT-CAD-HAL-NEXUS
Level 4 Sovereign Master CLI Console.
Pure ASCII Compliant.
"""
import argparse
import json
from src.runner import IndustrialAgentCadHalRunner


def main() -> None:
    parser = argparse.ArgumentParser(description="PG-MOD-59-INDUSTRIAL-AGENT-CAD-HAL-NEXUS Master CLI")
    parser.add_argument(
        "--mode",
        choices=["nominal", "torque_clamp", "mcp_deprecated", "fuse_disconnect", "critic_clamp"],
        default="nominal",
    )
    parser.add_argument("--json", action="store_true", help="Output raw JSON")
    args = parser.parse_args()

    runner = IndustrialAgentCadHalRunner()
    payload = {}
    if args.mode == "torque_clamp":
        payload["requested_torque_nm"] = 140.0
    elif args.mode == "mcp_deprecated":
        payload["mcp_method"] = "sampling/createMessage"
    elif args.mode == "fuse_disconnect":
        payload["remove_series_fuse_from_l2"] = True
    elif args.mode == "critic_clamp":
        payload["autogen_critic_turns"] = 9

    res = runner.execute_industrial_cycle(f"CLI-{args.mode.upper()}", payload)
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        print(
            f"[PG-MOD-59-INDUSTRIAL-AGENT-CAD-HAL-NEXUS] Status={res['status']} | "
            f"HAL={res['mcp_industrial_hal']['clamped_torque_nm']}Nm | "
            f"CAD9Layer={res['autocad_9layer']['cad_status']}(CC={res['autocad_9layer']['l2_connected_components']}) | "
            f"ZDR={res['residual_mb']:.2f}MB | Receipt={res['worm_receipt']}"
        )


if __name__ == "__main__":
    main()
