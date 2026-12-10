# -*- coding: utf-8 -*-
"""
PHANToM Grid - PG-MOD-104-HARBOR-RDMA-BRIDGE
Track A: Four-phase deterministic state machine orchestrator (_phase1 through _phase4).
Pure ASCII compliant (Section 3.4.24).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Sequence

from src.engine.collective_engine import RingCollectiveEngine
from src.engine.fabric_topology_planner import FabricTopologyPlanner, PeerNode
from src.engine.mlx_dispatch_bridge import (
    DampedMatmulBridge,
    HeterogeneousBalancer,
    MLXRuntimeProbe,
)
from src.engine.shard_planner import ShardPlanner
from src.kernels.rdma_fabric_kernel import (
    FabricIngressError,
    RdmaFabricKernel,
    VRAMCircuitBreakerError,
)

MODULE_ID = "PG-MOD-104-HARBOR-RDMA-BRIDGE"
DEFAULT_MATRIX_A = [[1.0, 2.0], [3.0, 4.0]]
DEFAULT_MATRIX_B = [[5.0, 6.0], [7.0, 8.0]]


class HarborRdmaBridgeRunner:
    """Four-phase deterministic runner for the Thunderbolt 5 RDMA bridge."""

    def __init__(self, audit_dir: Path) -> None:
        self.audit_dir = Path(audit_dir)
        self.audit_dir.mkdir(parents=True, exist_ok=True)
        self.kernel = RdmaFabricKernel(slab_bytes=4096)
        self.topology = FabricTopologyPlanner()
        self.shards = ShardPlanner()
        self.collective = RingCollectiveEngine()
        self.probe = MLXRuntimeProbe.detect()
        self.bridge = DampedMatmulBridge(backend=self.probe["backend"])
        self.state = "IDLE"

    @staticmethod
    def _build_nodes(raw: Sequence[Dict[str, Any]]) -> List[PeerNode]:
        if not raw:
            raise FabricIngressError("Empty peer manifest rejected at Phase 1.")
        nodes: List[PeerNode] = []
        for item in raw:
            if not isinstance(item, dict) or "node_id" not in item:
                raise FabricIngressError("Malformed peer manifest entry.")
            nodes.append(
                PeerNode(
                    node_id=str(item["node_id"]),
                    chip_class=str(item.get("chip_class", "APPLE_M_ULTRA")),
                    unified_memory_gb=float(item.get("unified_memory_gb", 512.0)),
                    tb5_ports=int(item.get("tb5_ports", 2)),
                    rdma_verbs=bool(item.get("rdma_verbs", True)),
                    os_family=str(item.get("os_family", "macOS")),
                )
            )
        return nodes

    def _phase1_ingress(self, payload: Dict[str, Any], nodes: Sequence[PeerNode]) -> float:
        self.state = "FABRIC_PROBE"
        return self.kernel.validate_frame(
            rank_count=len(nodes),
            seq_no=int(payload.get("seq_no", 0)),
            dtype=str(payload.get("dtype", "fp16")),
            payload_len=int(payload.get("payload_len", 4096)),
            sample=payload.get("sample_tensor", (0.5, 1.5)),
            tags=payload.get("frame_tags", ()),
        )

    def _phase2_staging(self, payload: Dict[str, Any]) -> bytearray:
        self.state = "SHARD_PLANNED"
        secret = payload.get("secret_bytes", b"HARBOR_TRANSIENT_TENSOR")
        if not isinstance(secret, (bytes, bytearray)):
            secret = str(secret).encode("ascii", errors="ignore")
        return self.kernel.stage_ring_slab(
            per_node_vram_gb=float(payload.get("vram_gb", 16.0)),
            secret_payload=bytes(secret),
        )

    def _phase3_compute(
        self,
        payload: Dict[str, Any],
        nodes: Sequence[PeerNode],
    ) -> Dict[str, Any]:
        self.state = "RDMA_EXCHANGE"
        topo = self.topology.plan(nodes)
        usable_ids = set(topo["ranks"])
        usable = [n for n in nodes if n.node_id in usable_ids]

        model = payload.get("model", {})
        dtype = str(payload.get("dtype", "fp16"))
        precision = 2 if dtype in ("fp16", "bf16") else 4
        shard = self.shards.plan(
            model_params_b=float(model.get("params_b", 30.0)),
            layers=int(model.get("layers", 80)),
            hidden_dim=int(model.get("hidden_dim", 8192)),
            precision_bytes=precision,
            nodes=usable,
            kv_tokens=int(model.get("kv_tokens", 2048)),
            tokens_per_step=int(model.get("tokens_per_step", 1)),
        )

        damped_pressure, factor = self.kernel.damp_pressure(
            congestion_ratio=float(payload.get("congestion_ratio", 0.25)),
            step_ratio=float(payload.get("step_ratio", 0.5)),
            engage_damping=bool(payload.get("engage_damping", False)),
        )
        if factor > 1.0:
            self.state = "DAMPED_1_35X"
        else:
            self.state = "NOMINAL_1_00X"

        buffers = payload.get("shards")
        if not buffers:
            buffers = self._default_shards(len(usable))
        reduced, mean, collective = self.collective.allreduce(buffers)
        if factor > 1.0:
            mean = [round(v / factor, 6) for v in mean]

        link = self.kernel.model_link_budget(
            total_bytes=int(collective["total_bytes"]),
            ranks=int(collective["ranks"]),
        )
        dispatch = self.bridge.run(
            payload.get("matrix_a", DEFAULT_MATRIX_A),
            payload.get("matrix_b", DEFAULT_MATRIX_B),
            damping=factor,
        )
        balancer = HeterogeneousBalancer.assign(usable, self.probe["available"])

        return {
            "topology": topo,
            "shard": shard,
            "damping_scalar": factor,
            "damped_pressure": damped_pressure,
            "allreduce_reduced": reduced,
            "allreduce_mean": mean,
            "collective": collective,
            "link": link,
            "dispatch": dispatch,
            "balancer": balancer,
        }

    @staticmethod
    def _default_shards(ranks: int) -> List[List[float]]:
        """Build a deterministic shard set whose length is a multiple of the rank count."""
        length = ranks * 8
        shards: List[List[float]] = []
        for rank in range(ranks):
            shards.append([float((rank + 1) * ((i % 7) + 1)) for i in range(length)])
        return shards

    def _phase4_governance(
        self,
        buf: bytearray,
        task_id: str,
        persist_receipt: bool = False,
    ) -> Dict[str, Any]:
        self.state = "ZDR_PURGE"
        zdr = self.kernel.execute_3pass_zdr_wipe(buf=buf, task_id=task_id)
        if persist_receipt:
            receipt_file = self.audit_dir / (zdr["worm_receipt_id"] + ".json")
            receipt_file.write_text(
                json.dumps(zdr, indent=2, ensure_ascii=True), encoding="utf-8"
            )
        self.state = "COMPLETED"
        return zdr

    def _append_ledger(self, record: Dict[str, Any]) -> None:
        ledger = self.audit_dir / "crossing_log.jsonl"
        with ledger.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, ensure_ascii=True) + "\n")

    def run(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        task_id = str(payload.get("task_id", "HARBOR_TASK_001"))
        persist_receipt = bool(payload.get("persist_receipt", False))
        record_ledger = bool(payload.get("record_ledger", True))
        buf = self.kernel._static_slab
        try:
            nodes = self._build_nodes(payload.get("nodes", []))
            ingress_us = self._phase1_ingress(payload, nodes)
            buf = self._phase2_staging(payload)
            comp = self._phase3_compute(payload, nodes)
            zdr = self._phase4_governance(
                buf=buf,
                task_id=task_id,
                persist_receipt=persist_receipt,
            )
            topo = comp["topology"]
            shard = comp["shard"]
            result = {
                "module_id": MODULE_ID,
                "task_id": task_id,
                "passed": True,
                "state": self.state,
                "ingress_latency_us": ingress_us,
                "topology": topo["topology"],
                "ranks": topo["ranks"],
                "head": topo["head"],
                "rank_count": topo["rank_count"],
                "excluded_peers": topo["excluded"],
                "degraded": topo["degraded"],
                "heterogeneous": topo["heterogeneous"],
                "aggregate_gbps": topo["aggregate_gbps"],
                "hop_latency_us": topo["hop_latency_us"],
                "tensor_parallel": shard["tensor_parallel"],
                "pipeline_stages": shard["pipeline_stages"],
                "max_node_vram_gb": shard["max_node_vram_gb"],
                "total_vram_gb": shard["total_vram_gb"],
                "imbalance_ratio": shard["imbalance_ratio"],
                "est_step_ms": shard["est_step_ms"],
                "damping_scalar": comp["damping_scalar"],
                "damped_pressure": comp["damped_pressure"],
                "allreduce_mean": comp["allreduce_mean"],
                "allreduce_hops": comp["collective"]["hops"],
                "effective_gbps": comp["link"]["effective_gbps"],
                "wire_ms": comp["link"]["wire_ms"],
                "backend": comp["dispatch"]["backend"],
                "output_digest": comp["dispatch"]["digest"],
                "metal_ranks": comp["balancer"]["metal_ranks"],
                "reference_ranks": comp["balancer"]["reference_ranks"],
                "zdr_passes": zdr["zdr_passes"],
                "zdr_verified": zdr["zdr_verified"],
                "residual_mb": zdr["residual_mb"],
                "residue_mb": zdr["residue_mb"],
                "worm_receipt_id": zdr["worm_receipt_id"],
                "receipt": zdr["worm_receipt_id"],
            }
            if record_ledger:
                self._append_ledger(
                    {
                        "module_id": MODULE_ID,
                        "task_id": task_id,
                        "topology": result["topology"],
                        "rank_count": result["rank_count"],
                        "damping": result["damping_scalar"],
                        "max_node_vram_gb": result["max_node_vram_gb"],
                        "backend": result["backend"],
                        "zdr_residual_mb": result["residual_mb"],
                        "worm_receipt_id": result["worm_receipt_id"],
                    }
                )
            return result
        except (FabricIngressError, VRAMCircuitBreakerError):
            self.state = "FAULT_LOCKED"
            self._phase4_governance(
                buf=buf,
                task_id=task_id + "_FAULT_PURGE",
                persist_receipt=False,
            )
            raise
