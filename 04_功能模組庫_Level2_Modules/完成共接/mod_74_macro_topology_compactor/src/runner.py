# -*- coding: utf-8 -*-
"""PHANToM Grid - MOD_74_MACRO_TOPOLOGY_COMPACTOR: CompactorRunner (Track A Outer State Machine).

Four-phase lifecycle: Raw Graph Ingress, Semantic Clustering, Cognitive Bandwidth Audit, WORM Sign-Off.
"""

import hashlib
import time
from typing import Any, Dict, List


class CompactorRunner:
    """Track A Outer State Machine managing macro topology lifecycle."""

    def __init__(self, project_name: str, max_visible_nodes: int = 4):
        self.project_name = project_name
        self.max_visible_nodes = max_visible_nodes
        self.current_phase = "INGRESS"
        self.compressed_graph: Dict[str, List[str]] = {}
        self.is_compliant = False

    def _phase1_ingress(self, raw_nodes: List[str]) -> bool:
        """Phase 1: Validates raw input topology node list."""
        if not raw_nodes or len(raw_nodes) == 0:
            raise ValueError("[PHASE 1 INGRESS REJECT] 輸入節點清單不可為空！")
        self.current_phase = "STAGING"
        return True

    def _phase2_staging(self, clustered_dict: Dict[str, List[str]]) -> None:
        """Phase 2: Loads clustered semantic blocks (Ingress, Core, Egress, Defense)."""
        self.compressed_graph = clustered_dict
        self.current_phase = "COMPUTE"

    def _phase3_compute(self) -> str:
        """Phase 3: Executes 3-box geometry projection and cognitive bandwidth audit."""
        active_macro_nodes = list(self.compressed_graph.keys())
        node_count = len(active_macro_nodes)

        # Cognitive bandwidth hard gate (cannot exceed max_visible_nodes, default 4)
        if node_count > self.max_visible_nodes:
            merged_core = []
            for k in active_macro_nodes:
                merged_core.extend(self.compressed_graph[k])
            self.compressed_graph = {
                "Ingress": ["Data Stream"],
                "PHANToM_Core": merged_core,
                "Egress": ["Actionable Result"],
            }

        self.is_compliant = True
        return self._generate_macro_mermaid()

    def _phase4_governance(self) -> Dict[str, Any]:
        """Phase 4: WORM Audit Receipt generation and SHA-256 seal."""
        if not self.is_compliant:
            raise RuntimeError("[PHASE 4 GOVERNANCE REJECT] 拓撲尚未通過帶寬門禁審計！")

        raw_token = f"{self.project_name}_{len(self.compressed_graph)}_{time.time()}"
        receipt_hash = hashlib.sha256(raw_token.encode("utf-8")).hexdigest()

        return {
            "status": "PRODUCTION_READY",
            "receipt_id": f"PG-RECEIPT-MACRO-{receipt_hash[:16].upper()}",
            "project": self.project_name,
            "visible_macro_nodes": len(self.compressed_graph),
            "governance": "COGNITIVE_BANDWIDTH_VERIFIED",
        }

    def _generate_macro_mermaid(self) -> str:
        """Generates minimal 3-box or 4-phase Mermaid flow."""
        keys = list(self.compressed_graph.keys())
        flow = " --> ".join([f"[{k}]" for k in keys])
        return f"graph LR\n    {flow}"
