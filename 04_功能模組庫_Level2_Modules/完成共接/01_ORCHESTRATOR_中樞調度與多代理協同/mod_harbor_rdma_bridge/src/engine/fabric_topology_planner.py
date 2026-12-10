# -*- coding: utf-8 -*-
"""
PHANToM Grid - PG-MOD-104-HARBOR-RDMA-BRIDGE
Track B1: Thunderbolt 5 peer discovery, RDMA eligibility and RING / TREE election.
Pure ASCII compliant (Section 3.4.24).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Sequence

from src.kernels.rdma_fabric_kernel import (
    FabricIngressError,
    TB5_BOOST_GBPS,
    TB5_SYMMETRIC_GBPS,
)

CHIP_CLASSES = frozenset(
    {"APPLE_M_ULTRA", "APPLE_M_MAX", "APPLE_M_PRO", "X86_CPU_FALLBACK"}
)
HOP_LATENCY_US = 18.0


@dataclass(frozen=True)
class PeerNode:
    """One physical peer reachable on the Thunderbolt 5 fabric."""

    node_id: str
    chip_class: str
    unified_memory_gb: float
    tb5_ports: int
    rdma_verbs: bool
    os_family: str = "macOS"


class FabricTopologyPlanner:
    """Deterministic fabric election. Never trusts a peer it cannot verify."""

    def plan(self, nodes: Sequence[PeerNode]) -> Dict[str, Any]:
        if not nodes:
            raise FabricIngressError("Empty fabric peer set rejected at Phase 1.")

        seen = set()
        for node in nodes:
            if node.node_id in seen:
                raise FabricIngressError("Duplicate peer node_id: %s" % node.node_id)
            seen.add(node.node_id)
            if node.chip_class not in CHIP_CLASSES:
                raise FabricIngressError("Unknown chip class: %s" % node.chip_class)
            if node.unified_memory_gb <= 0.0:
                raise FabricIngressError("Non-positive unified memory on %s" % node.node_id)

        usable = [n for n in nodes if n.rdma_verbs and n.tb5_ports >= 1]
        excluded = [n.node_id for n in nodes if n not in usable]
        if not usable:
            raise FabricIngressError(
                "No Thunderbolt 5 RDMA-capable peer in the fabric; refusing to degrade to zero."
            )

        count = len(usable)
        if count == 1:
            topology = "LOCAL_ONLY"
        elif count <= 4:
            topology = "RING"
        else:
            topology = "TREE"

        ranks = [n.node_id for n in usable]
        head = ranks[0]
        workers = ranks[1:]
        chip_classes = {n.chip_class for n in usable}
        heterogeneous = len(chip_classes) > 1
        aggregate_gbps = 0.0 if topology == "LOCAL_ONLY" else TB5_SYMMETRIC_GBPS * count
        hop_latency_us = 0.0 if topology == "LOCAL_ONLY" else HOP_LATENCY_US * (count - 1)

        return {
            "topology": topology,
            "head": head,
            "workers": workers,
            "ranks": ranks,
            "rank_count": count,
            "excluded": excluded,
            "degraded": bool(excluded),
            "heterogeneous": heterogeneous,
            "chip_classes": sorted(chip_classes),
            "aggregate_gbps": round(aggregate_gbps, 3),
            "boost_gbps": TB5_BOOST_GBPS,
            "hop_latency_us": round(hop_latency_us, 3),
            "mtu_bytes": 4096,
        }
