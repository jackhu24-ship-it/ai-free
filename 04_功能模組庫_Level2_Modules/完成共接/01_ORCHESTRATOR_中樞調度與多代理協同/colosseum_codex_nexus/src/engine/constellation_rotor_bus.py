"""
PHANToM Grid - PG-MOD-56-COLOSSEUM-CODEX
Pillar 2: New Constellation 50ms Multi-Concurrent Proposers (MCP) x Rotor Blind Consensus Bus.
Pure ASCII Compliant.
"""
import hashlib
from typing import Any, Dict, List


class ConstellationRotorBus:
    """Simulates 50ms MCP slots with Rotor commit-then-reveal encryption and 200ms 4-slot merge."""

    def __init__(self, slot_ms: int = 50, merge_slots: int = 4) -> None:
        self.slot_ms = slot_ms
        self.merge_slots = merge_slots
        self.alpenglow_finality_ms = 150

    def process_four_slot_window(self, slot_proposals: List[Dict[str, Any]]) -> Dict[str, Any]:
        committed_blocks: List[Dict[str, Any]] = []
        dropped_nodes: List[str] = []
        front_run_blocked = 0

        for prop in slot_proposals:
            proposer_id = str(prop.get("proposer_id", "HUB-NODE-0"))
            if bool(prop.get("node_crashed", False)):
                dropped_nodes.append(proposer_id)
                continue

            payload_str = str(prop.get("tx_payload", "NOMINAL_TX"))
            hash_locked = bool(prop.get("rotor_hash_locked", True))
            key_released_early = bool(prop.get("premature_key_release", False))

            if not hash_locked or key_released_early:
                front_run_blocked += 1
                dropped_nodes.append(proposer_id)
                continue

            commit_hash = hashlib.sha256(f"{proposer_id}:{payload_str}".encode("ascii")).hexdigest()[:16].upper()
            committed_blocks.append(
                {
                    "proposer_id": proposer_id,
                    "slot_index": int(prop.get("slot_index", 0)),
                    "priority_fee": int(prop.get("priority_fee", 100)),
                    "commit_hash": commit_hash,
                    "tx_payload": payload_str,
                }
            )

        ordered_blocks = sorted(
            committed_blocks,
            key=lambda b: (-b["priority_fee"], b["slot_index"], b["commit_hash"]),
        )

        return {
            "slot_duration_ms": self.slot_ms,
            "merge_window_ms": self.slot_ms * self.merge_slots,
            "alpenglow_finality_ms": self.alpenglow_finality_ms,
            "ordered_block_count": len(ordered_blocks),
            "ordered_commits": [b["commit_hash"] for b in ordered_blocks],
            "dropped_nodes": dropped_nodes,
            "front_run_attempts_blocked": front_run_blocked,
            "single_point_of_failure": False,
        }
