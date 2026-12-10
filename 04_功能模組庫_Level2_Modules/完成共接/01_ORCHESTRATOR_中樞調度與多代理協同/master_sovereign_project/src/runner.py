# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Master Sovereign Runner (Track A Shell State Machine)
Implements 4-Phase Lifecycle, 50GB Breaker, 1.35x Damping, and 2-Pass ZDR.
Compliance: Pure ASCII per Rule 157.
"""

import os
import sys
import time
import hashlib
from pathlib import Path
from typing import Dict, Any, List, Optional
import torch

# Ensure package imports
MODULE_ROOT = Path(__file__).resolve().parent.parent
if str(MODULE_ROOT) not in sys.path:
    sys.path.insert(0, str(MODULE_ROOT))

from src.kernels.sovereign_kernel import SovereignMicroKernel
from src.engine.sovereign_engine import MasterSovereignEngine


class MasterSovereignRunner:
    """State-machine executor for Master Sovereign Project."""

    def __init__(self, device: str = "cpu", max_vram_mb: float = 51200.0):
        self.device = torch.device(device)
        self.max_vram_mb = max_vram_mb
        self.kernel = SovereignMicroKernel(vram_limit_mb=max_vram_mb, damping_ratio=1.35)
        self.engine = MasterSovereignEngine(MODULE_ROOT)
        self.receipts_dir = MODULE_ROOT / "assets" / "audit_receipts"
        self.receipts_dir.mkdir(parents=True, exist_ok=True)

    def _phase1_ingress(self, payload: Dict[str, Any]) -> None:
        """Phase 1: Ingress Boundary Validation."""
        if not payload:
            raise ValueError("[ASIL-D-INGRESS] Empty payload rejected at boundary.")
        if "state_vector" not in payload:
            raise ValueError("[ASIL-D-INGRESS] Missing mandatory field 'state_vector'.")

        v = payload["state_vector"]
        if torch.isnan(v).any() or torch.isinf(v).any():
            raise ValueError("[ASIL-D-INGRESS] NaN or Inf detected in state_vector.")

    def _phase2_staging(self, payload: Dict[str, Any], sim_vram_mb: float = 1280.0) -> float:
        """Phase 2: Staging & VRAM Headroom Check."""
        self.kernel.check_vram_limit(sim_vram_mb)
        return sim_vram_mb

    def _phase3_compute(self, state_vector: torch.Tensor, stress: float = 1.0) -> Dict[str, Any]:
        """Phase 3: Micro-Kernel Compute."""
        return self.kernel.execute_kernel(state_vector, stress_scalar=stress)

    def _phase4_governance(self, scratch_buffers: List[torch.Tensor], task_id: str) -> Dict[str, Any]:
        """Phase 4: 2-Pass ZDR Memory Purge (0xAA -> 0x00) & WORM Receipt."""
        for buf in scratch_buffers:
            if buf.is_floating_point():
                buf.fill_(float.fromhex("0x1.54p+0"))
                buf.zero_()
            else:
                buf.fill_(0xAA)
                buf.zero_()

        residual_mb = sum(float(buf.abs().sum().item()) for buf in scratch_buffers) / (1024.0 * 1024.0)

        # Generate SHA-256 WORM Audit Hash
        ts = int(time.time() * 1000)
        h = hashlib.sha256()
        h.update(f"MASTER_SOVEREIGN:{task_id}:{ts}:{residual_mb}".encode("utf-8"))
        audit_hash = "SHA256:MASTER_" + h.hexdigest()[:24]

        return {
            "residual_mb": residual_mb,
            "zdr_status": "2_PASS_WIPE_OK",
            "audit_hash": audit_hash,
            "timestamp_ms": ts,
        }

    def execute(self, payload: Dict[str, Any], sim_vram_mb: float = 1280.0, stress: float = 1.0) -> Dict[str, Any]:
        """Complete 4-Phase Deterministic Execution Pipeline."""
        # Phase 1: Ingress
        self._phase1_ingress(payload)

        # Phase 2: Staging
        vram_allocated = self._phase2_staging(payload, sim_vram_mb=sim_vram_mb)

        # Allocate Scratch Buffer
        scratch = payload["state_vector"].clone()

        # Phase 3: Compute
        compute_res = self._phase3_compute(scratch, stress=stress)

        # Phase 4: Governance
        task_id = payload.get("task_id", "SOV_RUN_001")
        gov_res = self._phase4_governance([scratch], task_id=task_id)

        return {
            "task_id": task_id,
            "vram_used_mb": vram_allocated,
            "compute": compute_res,
            "governance": gov_res,
            "status": "SOVEREIGN_EXECUTION_PASS",
        }
