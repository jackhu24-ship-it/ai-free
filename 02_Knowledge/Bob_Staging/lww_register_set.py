"""
lww_register_set.py — Last-Write-Wins (LWW) Register Set CRDT.

A conflict-free replicated data type where each key stores the value
written at the highest Lamport clock.  Ties are broken deterministically
by comparing node_id strings (higher string wins), which is consistent
across every node in the cluster as long as node IDs are unique.
"""
from __future__ import annotations

from typing import Any


class LWWRegisterSet:
    """Last-Write-Wins Register Set for a named replica node."""

    def __init__(self, node_id: str) -> None:
        if not node_id:
            raise ValueError("node_id must be a non-empty string")
        self.node_id: str = node_id
        # Internal store: key -> {"value": Any, "clock": int, "node": str}
        self._store: dict[str, dict[str, Any]] = {}

    # ------------------------------------------------------------------
    # Mutators
    # ------------------------------------------------------------------

    def set(self, key: str, val: Any, lamport_clock: int) -> None:
        """Write *val* for *key* if *lamport_clock* dominates the stored one.

        Tie-breaking rule: the replica whose ``node_id`` is lexicographically
        greater wins (``self.node_id > current['node']``).
        """
        current = self._store.get(key)
        if current is None:
            # No existing entry – always accept.
            self._store[key] = {"value": val, "clock": lamport_clock, "node": self.node_id}
            return

        if lamport_clock > current["clock"]:
            self._store[key] = {"value": val, "clock": lamport_clock, "node": self.node_id}
        elif lamport_clock == current["clock"] and self.node_id > current["node"]:
            self._store[key] = {"value": val, "clock": lamport_clock, "node": self.node_id}
        # Otherwise the existing entry dominates; discard the incoming write.

    def merge_peer_state(self, peer_records: list[dict[str, Any]]) -> None:
        """Idempotently merge a peer's exported state into this replica.

        Each record must have ``key``, ``value``, ``clock``, and ``node``
        fields (i.e. the format produced by :meth:`export_state`).
        """
        for record in peer_records:
            key = record["key"]
            current = self._store.get(key)
            if current is None:
                self._store[key] = {
                    "value": record["value"],
                    "clock": record["clock"],
                    "node": record["node"],
                }
            elif record["clock"] > current["clock"]:
                self._store[key] = {
                    "value": record["value"],
                    "clock": record["clock"],
                    "node": record["node"],
                }
            elif record["clock"] == current["clock"] and record["node"] > current["node"]:
                self._store[key] = {
                    "value": record["value"],
                    "clock": record["clock"],
                    "node": record["node"],
                }

    # ------------------------------------------------------------------
    # Accessors
    # ------------------------------------------------------------------

    def get(self, key: str) -> Any:
        """Return the current value for *key*, or ``None`` if absent."""
        entry = self._store.get(key)
        return entry["value"] if entry is not None else None

    def export_state(self) -> list[dict[str, Any]]:
        """Return a serialisable snapshot of every register in this set."""
        return [
            {"key": k, "value": v["value"], "clock": v["clock"], "node": v["node"]}
            for k, v in self._store.items()
        ]
