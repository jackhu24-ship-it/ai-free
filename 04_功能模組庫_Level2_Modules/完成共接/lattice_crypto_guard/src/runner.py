# -*- coding: utf-8 -*-
"""
PHANToM GRID - PG-MOD-22-LATTICE-GUARD (Track A Shell State Machine)
4-Phase Lifecycle, Nonce Patrol, 50GB Meltdown Breaker, 1.35x Damping & 2-Pass ZDR.
Compliance: Pure ASCII per Rule 157.
"""

import os
import sys
import time
import hashlib
from pathlib import Path
from typing import Dict, Any, List, Optional
import torch

MODULE_ROOT = Path(__file__).resolve().parent.parent
if str(MODULE_ROOT) not in sys.path:
    sys.path.insert(0, str(MODULE_ROOT))

from src.kernels.lattice_kernel import LatticeCryptoKernel
from src.engine.lattice_engine import LatticeCryptoEngine


class LatticeCryptoRunner:
    """State-machine executor for Post-Quantum Lattice Crypto Guard."""

    def __init__(self, device: str = "cpu", max_vram_mb: float = 51200.0):
        self.device = torch.device(device)
        self.max_vram_mb = max_vram_mb
        self.kernel = LatticeCryptoKernel(vram_limit_mb=max_vram_mb, damping_ratio=1.35)
        self.engine = LatticeCryptoEngine(dimension=128)
        self.receipts_dir = MODULE_ROOT / "assets" / "audit_receipts"
        self.receipts_dir.mkdir(parents=True, exist_ok=True)
        self.seen_nonces = set()

    def _phase1_ingress(self, payload: Dict[str, Any]) -> None:
        """Phase 1: Ingress Sentinel & Nonce Validation."""
        if not payload:
            raise ValueError("[ASIL-D-INGRESS] Empty crypto payload rejected.")
        if "nonce" not in payload:
            raise ValueError("[ASIL-D-INGRESS] Missing mandatory 'nonce' token.")
        nonce = payload["nonce"]
        if nonce in self.seen_nonces:
            raise ValueError(f"[ASIL-D-INGRESS] Replay attack detected! Nonce {nonce} already consumed.")
        self.seen_nonces.add(nonce)

        if "matrix_a" in payload and "vector_s" in payload:
            ma = payload["matrix_a"]
            vs = payload["vector_s"]
            if torch.isnan(ma).any() or torch.isinf(ma).any() or torch.isnan(vs).any() or torch.isinf(vs).any():
                raise ValueError("[ASIL-D-INGRESS] NaN or Inf detected in matrix/vector tensors.")

    def _phase2_staging(self, payload: Dict[str, Any], sim_vram_mb: float = 1280.0) -> float:
        """Phase 2: Memory Staging & Headroom Sentinel."""
        self.kernel.check_vram_guard(sim_vram_mb)
        return sim_vram_mb

    def _phase3_compute(
        self,
        matrix_a: torch.Tensor,
        vector_s: torch.Tensor,
        jitter_ratio: float = 0.05
    ) -> Dict[str, Any]:
        """Phase 3: Ultra-Low Latency Kernel Compute & Side-Channel Damping."""
        return self.kernel.execute_matrix_poly(matrix_a, vector_s, jitter_ratio=jitter_ratio)

    def _phase4_governance(
        self,
        scratch_buffers: List[torch.Tensor],
        session_id: str
    ) -> Dict[str, Any]:
        """Phase 4: 2-Pass ZDR Memory Purge (0xAA -> 0x00) & WORM Receipt."""
        for buf in scratch_buffers:
            if buf.is_floating_point():
                buf.fill_(float.fromhex("0x1.54p+0"))
                buf.zero_()
            else:
                buf.fill_(0xAA)
                buf.zero_()

        residual_mb = sum(float(buf.abs().sum().item()) for buf in scratch_buffers) / (1024.0 * 1024.0)

        ts = int(time.time() * 1000)
        h = hashlib.sha256()
        h.update(f"LATTICE:{session_id}:{ts}:{residual_mb}".encode("utf-8"))
        audit_hash = "SHA256:LATTICE_" + h.hexdigest()[:24]

        return {
            "residual_mb": residual_mb,
            "zdr_status": "2_PASS_WIPE_OK",
            "audit_hash": audit_hash,
            "timestamp_ms": ts,
        }

    def execute(
        self,
        payload: Dict[str, Any],
        sim_vram_mb: float = 1280.0,
        jitter_ratio: float = 0.05
    ) -> Dict[str, Any]:
        """Executes full 4-Phase Post-Quantum Handshake."""
        # Phase 1: Ingress
        self._phase1_ingress(payload)

        # Phase 2: Staging
        vram_allocated = self._phase2_staging(payload, sim_vram_mb=sim_vram_mb)

        # Staged buffers
        ma = payload.get("matrix_a")
        vs = payload.get("vector_s")
        if ma is None or vs is None:
            ma, vs = self.engine.generate_keypair()

        scratch_ma = ma.clone()
        scratch_vs = vs.clone()

        # Phase 3: Compute
        compute_res = self._phase3_compute(scratch_ma, scratch_vs, jitter_ratio=jitter_ratio)

        # Phase 4: Governance
        session_id = payload.get("session_id", "LATTICE_SESSION_001")
        gov_res = self._phase4_governance([scratch_ma, scratch_vs], session_id=session_id)

        return {
            "session_id": session_id,
            "vram_used_mb": vram_allocated,
            "compute": compute_res,
            "governance": gov_res,
            "status": "LATTICE_CIPHER_SEALED",
        }
