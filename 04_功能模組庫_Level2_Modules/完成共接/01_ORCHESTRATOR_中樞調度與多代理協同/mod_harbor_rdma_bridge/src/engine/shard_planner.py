# -*- coding: utf-8 -*-
"""
PHANToM Grid - PG-MOD-104-HARBOR-RDMA-BRIDGE
Track B2: Tensor / pipeline partition planner with a per-node 50.0 GB VRAM fuse.
Pure ASCII compliant (Section 3.4.24).
"""
from __future__ import annotations

import math
from typing import Any, Dict, Sequence

from src.engine.fabric_topology_planner import PeerNode
from src.kernels.rdma_fabric_kernel import (
    FabricIngressError,
    TB5_SYMMETRIC_GBPS,
    VRAM_HARD_LIMIT_GB,
    VRAM_WARNING_GB,
    VRAMCircuitBreakerError,
)

PEAK_TFLOPS_PER_NODE = 40.0
ACTIVATION_OVERHEAD_GB = 1.0
BALANCE_TOLERANCE = 1.35


class ShardPlanner:
    """Capacity-weighted partitioner. Weights follow unified memory, not equal split."""

    def plan(
        self,
        model_params_b: float,
        layers: int,
        hidden_dim: int,
        precision_bytes: int,
        nodes: Sequence[PeerNode],
        kv_tokens: int = 2048,
        tokens_per_step: int = 1,
    ) -> Dict[str, Any]:
        if not nodes:
            raise FabricIngressError("Shard planning requires at least one RDMA rank.")
        if model_params_b <= 0.0 or layers <= 0 or hidden_dim <= 0:
            raise FabricIngressError("Malformed model contract for shard planning.")
        if precision_bytes not in (2, 4):
            raise FabricIngressError("Precision must be fp16/bf16 (2) or fp32 (4) bytes.")
        if not math.isfinite(model_params_b):
            raise FabricIngressError("Non-finite model parameter count rejected.")

        count = len(nodes)
        weight_bytes = model_params_b * 1e9 * precision_bytes
        kv_bytes = 2.0 * layers * hidden_dim * kv_tokens * precision_bytes
        capacities = [max(1.0, n.unified_memory_gb) for n in nodes]
        total_capacity = float(sum(capacities))
        shares = [c / total_capacity for c in capacities]

        per_node: list = []
        for node, share in zip(nodes, shares):
            node_weight = weight_bytes * share
            node_kv = kv_bytes * share
            vram_gb = round((node_weight + node_kv) / 1e9 + ACTIVATION_OVERHEAD_GB, 4)
            if vram_gb >= VRAM_HARD_LIMIT_GB:
                raise VRAMCircuitBreakerError(
                    "Node %s VRAM fuse tripped at %.4f GB (limit %.1f GB)"
                    % (node.node_id, vram_gb, VRAM_HARD_LIMIT_GB)
                )
            per_node.append(
                {
                    "node_id": node.node_id,
                    "chip_class": node.chip_class,
                    "share_pct": round(share * 100.0, 3),
                    "weight_gb": round(node_weight / 1e9, 4),
                    "kv_cache_gb": round(node_kv / 1e9, 4),
                    "vram_gb": vram_gb,
                    "warning": vram_gb >= VRAM_WARNING_GB,
                    "layers": max(1, int(layers * share)),
                }
            )

        max_vram = max(item["vram_gb"] for item in per_node)
        min_vram = min(item["vram_gb"] for item in per_node)
        imbalance = round(max_vram / min_vram, 4) if min_vram > 0.0 else 0.0

        tensor_parallel = count
        pipeline_stages = max(1, int(layers // count))
        activation_bytes = int(hidden_dim * tokens_per_step * precision_bytes * layers)
        compute_seconds = (2.0 * model_params_b * 1e9 * tokens_per_step) / (
            PEAK_TFLOPS_PER_NODE * 1e12 * count
        )
        comm_seconds = (activation_bytes * 8.0) / (
            TB5_SYMMETRIC_GBPS * 1e9 * max(1, count)
        )
        est_step_ms = round((compute_seconds + comm_seconds) * 1000.0, 4)

        return {
            "tensor_parallel": tensor_parallel,
            "pipeline_stages": pipeline_stages,
            "precision_bytes": precision_bytes,
            "model_params_b": round(model_params_b, 4),
            "weight_total_gb": round(weight_bytes / 1e9, 4),
            "kv_total_gb": round(kv_bytes / 1e9, 4),
            "per_node": per_node,
            "max_node_vram_gb": max_vram,
            "total_vram_gb": round(sum(item["vram_gb"] for item in per_node), 4),
            "imbalance_ratio": imbalance,
            "balanced": imbalance <= BALANCE_TOLERANCE,
            "activation_allreduce_bytes": activation_bytes,
            "est_step_ms": est_step_ms,
        }
