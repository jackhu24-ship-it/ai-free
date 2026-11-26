"""
PHANToM Grid - PG-MOD-56-COLOSSEUM-CODEX
Level 4 Sovereign Master CLI Console (Zero Memory Burden 1-5 Menu + Dual JSON/TUI).
Pure ASCII Compliant.
"""
import argparse
import json
import sys
from src.runner import ColosseumCodexRunner


def main() -> None:
    parser = argparse.ArgumentParser(description="PG-MOD-56-COLOSSEUM-CODEX Master CLI")
    parser.add_argument("--mode", choices=["nominal", "aristotle", "rotor", "tee", "xark"], default="nominal")
    parser.add_argument("--json", action="store_true", help="Output raw JSON")
    args = parser.parse_args()

    runner = ColosseumCodexRunner()
    payload = {"pull_amount_usdc": 100.0, "mandate_cap_usdc": 500.0}
    if args.mode == "aristotle":
        payload["inject_rounding_drift"] = True
    elif args.mode == "rotor":
        payload["slot_proposals"] = [
            {"proposer_id": "HUB-1", "slot_index": 1, "priority_fee": 300, "rotor_hash_locked": True},
            {"proposer_id": "HUB-2", "slot_index": 2, "priority_fee": 900, "premature_key_release": True},
        ]
    elif args.mode == "tee":
        payload["witness_compute_units"] = 1420
    elif args.mode == "xark":
        payload["pull_amount_usdc"] = 800.0

    res = runner.execute_codex_cycle(f"CLI-{args.mode.upper()}", payload)
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        print(
            f"[PG-MOD-56-COLOSSEUM-CODEX] Status={res['status']} | "
            f"Lean={res['aristotle_lean']['verdict']} | "
            f"RotorBlocks={res['constellation_rotor']['ordered_block_count']} | "
            f"TEE={res['tee_enclave']['witness_cu']}CU | "
            f"ZK={res['xark_groth16_mandate']['proof_size_bytes']}B | "
            f"ZDR={res['residual_mb']:.2f}MB | Receipt={res['worm_receipt']}"
        )


if __name__ == "__main__":
    main()
