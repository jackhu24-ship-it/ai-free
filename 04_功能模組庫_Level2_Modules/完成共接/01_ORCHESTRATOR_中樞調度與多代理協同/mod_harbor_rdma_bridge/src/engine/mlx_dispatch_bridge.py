# -*- coding: utf-8 -*-
"""
PHANToM Grid - PG-MOD-104-HARBOR-RDMA-BRIDGE
Track B1: Apple Harbor / MLX runtime probe, damped matmul bridge and rank balancer.
Pure ASCII compliant (Section 3.4.24).
"""
from __future__ import annotations

import hashlib
import importlib.util
import math
from typing import Any, Dict, List, Sequence

from src.engine.fabric_topology_planner import PeerNode
from src.kernels.rdma_fabric_kernel import FabricIngressError


class MLXRuntimeProbe:
    """Detects the MLX Metal backend without importing it on the hot path."""

    @staticmethod
    def detect() -> Dict[str, Any]:
        spec = importlib.util.find_spec("mlx")
        if spec is not None:
            return {
                "backend": "MLX_METAL",
                "available": True,
                "origin": spec.origin,
                "fallback": False,
            }
        return {
            "backend": "REFERENCE_CPU",
            "available": False,
            "origin": None,
            "fallback": True,
        }


class DampedMatmulBridge:
    """Executes the shard-local matmul with an optional 1.35x damping scale."""

    def __init__(self, backend: str = "REFERENCE_CPU") -> None:
        self.backend = backend

    def run(
        self,
        matrix_a: Sequence[Sequence[float]],
        matrix_b: Sequence[Sequence[float]],
        damping: float = 1.0,
    ) -> Dict[str, Any]:
        if not matrix_a or not matrix_b:
            raise FabricIngressError("Empty matmul operand rejected.")
        rows = len(matrix_a)
        inner = len(matrix_a[0])
        if inner == 0 or any(len(row) != inner for row in matrix_a):
            raise FabricIngressError("Ragged matrix_a rejected.")
        cols = len(matrix_b[0])
        if cols == 0 or len(matrix_b) != inner or any(len(row) != cols for row in matrix_b):
            raise FabricIngressError("Shape mismatch between matrix_a and matrix_b.")

        scale = 1.0 / (damping if damping else 1.0)
        out: List[List[float]] = []
        for i in range(rows):
            src = matrix_a[i]
            row: List[float] = []
            for j in range(cols):
                acc = 0.0
                for k in range(inner):
                    a = src[k]
                    b = matrix_b[k][j]
                    if not math.isfinite(a) or not math.isfinite(b):
                        raise FabricIngressError("Non-finite matmul operand rejected.")
                    acc += a * b
                row.append(round(acc * scale, 9))
            out.append(row)

        serialized = ";".join(",".join("%.9f" % v for v in row) for row in out)
        digest = hashlib.sha256(serialized.encode("ascii")).hexdigest()
        return {
            "backend": self.backend,
            "shape": [rows, cols],
            "damping_scale": round(scale, 6),
            "output": out,
            "digest": digest,
        }


class HeterogeneousBalancer:
    """Maps ranks onto Metal or CPU reference lanes and reports assignment skew."""

    @staticmethod
    def assign(nodes: Sequence[PeerNode], metal_available: bool) -> Dict[str, Any]:
        mapping: Dict[str, str] = {}
        for node in nodes:
            on_metal = metal_available and node.chip_class.startswith("APPLE")
            mapping[node.node_id] = "METAL_MLX" if on_metal else "REFERENCE_CPU"
        metal = sum(1 for v in mapping.values() if v == "METAL_MLX")
        reference = len(mapping) - metal
        skew = 0.0
        if mapping:
            skew = round(abs(metal - reference) / float(len(mapping)) * 100.0, 3)
        return {
            "mapping": mapping,
            "metal_ranks": metal,
            "reference_ranks": reference,
            "skew_pct": skew,
        }
