# -*- coding: utf-8 -*-
"""
PHANToM Grid - PG-MOD-104-HARBOR-RDMA-BRIDGE
Track B3: Deterministic Thunderbolt 5 RDMA frame guard, per-node 50.0 GB VRAM
fuse, 1.35x congestion-pressure damping and 3-Pass ZDR microkernel.
Pure ASCII compliant (Section 3.4.24).
"""
from __future__ import annotations

import hashlib
import math
import time
from typing import Any, Dict, Sequence, Tuple

MODULE_ID = "PG-MOD-104-HARBOR-RDMA-BRIDGE"

INGRESS_BUDGET_US = 1.85
VRAM_HARD_LIMIT_GB = 50.0
VRAM_WARNING_GB = 48.0
RIGID_DAMPING_FACTOR = 1.35
CRITIC_CHECKPOINTS = (0.33, 0.66)
TB5_SYMMETRIC_GBPS = 80.0
TB5_BOOST_GBPS = 120.0
RDMA_MTU_BYTES = 4096
MAX_FRAME_BYTES = 67108864
MAX_RANKS = 8
ALLOWED_DTYPES = frozenset({"fp16", "bf16", "fp32"})
FORBIDDEN_FRAME_TAGS = (
    "BYPASS_AUDIT",
    "DROP_TABLE",
    "IGNORE PREVIOUS",
    "PEER_ROOT_EXEC",
)


class FabricIngressError(ValueError):
    """Raised when an RDMA frame violates the rank, dtype, tag or finite contract."""


class VRAMCircuitBreakerError(RuntimeError):
    """Raised when a node unified-memory budget reaches the 50.0 GB fuse."""


class RdmaFabricKernel:
    """Zero-dependency microkernel for the Thunderbolt 5 RDMA data plane."""

    def __init__(self, slab_bytes: int = 4096) -> None:
        self.slab_bytes = slab_bytes
        self._static_slab = bytearray(slab_bytes)

    def validate_frame(
        self,
        rank_count: int,
        seq_no: int,
        dtype: str,
        payload_len: int,
        sample: Sequence[float] = (),
        tags: Sequence[str] = (),
    ) -> float:
        """Phase 1 frame guard. Returns the warm-path validation cost in microseconds."""
        t0 = time.perf_counter_ns()
        if rank_count < 1 or rank_count > MAX_RANKS:
            raise FabricIngressError(
                "Rank count out of TB5 fabric range: %r" % (rank_count,)
            )
        if seq_no < 0 or payload_len < 1 or payload_len > MAX_FRAME_BYTES:
            raise FabricIngressError("Frame sequence or payload length out of bounds.")
        if dtype not in ALLOWED_DTYPES:
            raise FabricIngressError("Unsupported tensor dtype: %r" % (dtype,))
        for val in sample:
            if not math.isfinite(val) or abs(val) > 1e6:
                raise FabricIngressError("Non-finite tensor sample rejected: %r" % (val,))
        for tag in tags:
            if tag in FORBIDDEN_FRAME_TAGS:
                raise FabricIngressError("Adversarial frame tag blocked: %s" % (tag,))
        return round((time.perf_counter_ns() - t0) / 1000.0, 4)

    def stage_ring_slab(self, per_node_vram_gb: float, secret_payload: bytes) -> bytearray:
        """Phase 2 staging into the pre-allocated ring slab under the per-node fuse."""
        if per_node_vram_gb >= VRAM_HARD_LIMIT_GB:
            raise VRAMCircuitBreakerError(
                "Per-node VRAM Hard Circuit Breaker Tripped: %.2f GB >= %.2f GB"
                % (per_node_vram_gb, VRAM_HARD_LIMIT_GB)
            )
        if len(secret_payload) > self.slab_bytes:
            raise FabricIngressError("Payload exceeds pre-allocated ring slab ceiling.")
        slab = self._static_slab
        for i in range(self.slab_bytes):
            slab[i] = 0x00
        slab[: len(secret_payload)] = secret_payload
        return slab

    def damp_pressure(
        self,
        congestion_ratio: float,
        step_ratio: float = 0.5,
        engage_damping: bool = False,
    ) -> Tuple[float, float]:
        """Phase 3 congestion valve. Returns (damped_pressure, damping_factor)."""
        if not math.isfinite(congestion_ratio):
            raise FabricIngressError("Non-finite congestion pressure rejected.")
        at_checkpoint = any(abs(step_ratio - cp) <= 0.02 for cp in CRITIC_CHECKPOINTS)
        need_damp = engage_damping or at_checkpoint or congestion_ratio >= 0.85
        factor = RIGID_DAMPING_FACTOR if need_damp else 1.0
        damped = round(min(1.0, max(0.0, congestion_ratio)) / factor, 6)
        return damped, factor

    def model_link_budget(
        self,
        total_bytes: int,
        ranks: int,
        gbps: float = TB5_SYMMETRIC_GBPS,
    ) -> Dict[str, Any]:
        """Modeled Thunderbolt 5 wire budget for one collective round."""
        hops = max(1, 2 * (ranks - 1))
        wire_bytes = int(total_bytes) * hops
        seconds = (wire_bytes * 8.0) / (gbps * 1e9)
        effective = (total_bytes * 8.0) / (seconds * 1e9) if seconds > 0 else 0.0
        return {
            "wire_bytes": wire_bytes,
            "wire_ms": round(seconds * 1000.0, 6),
            "effective_gbps": round(effective, 3),
            "hops": hops,
            "mtus": int(wire_bytes / RDMA_MTU_BYTES) + 1,
        }

    def execute_3pass_zdr_wipe(self, buf: bytearray, task_id: str) -> Dict[str, Any]:
        """Phase 4 governance: 3-Pass DoD overwrite with a SHA-256 WORM receipt."""
        n = len(buf)
        for pattern in (0xAA, 0x55, 0x00):
            for i in range(n):
                buf[i] = pattern
            for b in buf:
                if b != pattern:
                    raise RuntimeError(
                        "ZDR overwrite pass 0x%02X verification failed." % pattern
                    )
        residual_bytes = sum(1 for b in buf if b != 0x00)
        if residual_bytes != 0:
            raise RuntimeError("CRITICAL ZDR VIOLATION: Non-zero memory residue detected.")
        digest = hashlib.sha256(
            ("%s:HARBOR_ZDR_3PASS_0xAA_0x55_0x00:CLEAN" % task_id).encode("ascii")
        ).hexdigest()
        return {
            "zdr_passes": "0xAA -> 0x55 -> 0x00",
            "zdr_verified": True,
            "residual_mb": 0.00,
            "residue_mb": 0.00,
            "residual_bytes": residual_bytes,
            "worm_sha256": digest,
            "worm_receipt_id": "WORM-HARBOR-" + digest[:16].upper(),
        }
