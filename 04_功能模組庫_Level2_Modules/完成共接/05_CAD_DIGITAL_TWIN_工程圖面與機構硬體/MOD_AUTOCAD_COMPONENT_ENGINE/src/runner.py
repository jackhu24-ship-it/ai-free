"""
PHANToM Grid - PG-MOD-42-AUTOCAD-COMPONENT-ENGINE: Track B1 & Track A Orchestrator
Executes 4-Phase Deterministic Pipeline (_phase1_ingress -> _phase4_governance).
Pure ASCII Compliant.
"""
from __future__ import annotations

import hashlib
from datetime import datetime, timezone
from typing import Any, Dict, List

from src.kernels.cad_guard_microkernel import (
    CADGuardMicrokernel,
    MAX_MICROKERNEL_LATENCY_US,
)


class AutoCADComponentRunner:
    def __init__(self, scratchpad_size: int = 4096) -> None:
        self.microkernel = CADGuardMicrokernel()
        self.scratchpad = bytearray(scratchpad_size)

    def _phase1_ingress(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        if not payload or "blocks" not in payload or not payload["blocks"]:
            raise ValueError("Ingress Error: Payload must contain non-empty 'blocks' list.")

        file_name = str(payload.get("file_name", ""))
        is_readonly = bool(payload.get("is_readonly", False))
        lisp_ops = [str(op) for op in payload.get("lisp_ops", ["EXTRACT_BLOCKS"])]

        self.microkernel.validate_ingress_security(file_name, is_readonly, lisp_ops)
        return {
            "file_name": file_name,
            "is_readonly": is_readonly,
            "lisp_ops": lisp_ops,
            "blocks": payload["blocks"],
            "overlap_detected": bool(payload.get("overlap_detected", False)),
            "geometric_residual": float(payload.get("geometric_residual", 0.05)),
        }

    def _phase2_staging(self, current_vram_gb: float) -> Dict[str, Any]:
        vram_status = self.microkernel.check_vram_fuse(current_vram_gb)
        for i in range(len(self.scratchpad)):
            self.scratchpad[i] = 0x55
        return {"vram_status": vram_status, "arena_bytes": len(self.scratchpad)}

    def _phase3_compute(self, staged_data: Dict[str, Any]) -> Dict[str, Any]:
        extracted_bom: List[Dict[str, Any]] = []
        max_kernel_us = 0.0
        applied_scalar = 1.0

        for idx, blk in enumerate(staged_data["blocks"]):
            coords = [float(v) for v in blk.get("coords", [0.0, 0.0, 0.0])]
            stabilized_coords, scalar, lat_us = self.microkernel.compute_rigid_damping(
                coords,
                residual=staged_data["geometric_residual"],
                overlap_detected=staged_data["overlap_detected"],
            )
            max_kernel_us = max(max_kernel_us, lat_us)
            applied_scalar = max(applied_scalar, scalar)

            extracted_bom.append({
                "item_seq": idx + 1,
                "block_name": str(blk.get("name", f"BLK_{idx}")),
                "layer": str(blk.get("layer", "MECH_OUTLINE")),
                "stabilized_coords": [round(x, 4) for x in stabilized_coords],
                "attributes": blk.get("attributes", {}),
            })

        return {
            "bom_items": extracted_bom,
            "component_count": len(extracted_bom),
            "damping_scalar": applied_scalar,
            "max_kernel_latency_us": round(max_kernel_us, 4),
            "latency_sla_ok": max_kernel_us <= MAX_MICROKERNEL_LATENCY_US,
        }

    def _phase4_governance(self, file_name: str, compute_res: Dict[str, Any]) -> Dict[str, Any]:
        zdr_proof = self.microkernel.execute_2pass_zdr_wipe(self.scratchpad)
        ts_utc = datetime.now(timezone.utc).isoformat()
        seed = f"PG-MOD-42|{file_name}|{compute_res['component_count']}|{ts_utc}"
        master_sha256 = hashlib.sha256(seed.encode("utf-8")).hexdigest()
        worm_receipt = f"WORM-CAD42-{master_sha256[:16].upper()}"

        return {
            "zdr_verified": zdr_proof.verified_zero,
            "residual_mb": zdr_proof.residual_mb,
            "wipe_passes": [zdr_proof.pass1_pattern, zdr_proof.pass2_pattern],
            "worm_receipt": worm_receipt,
            "master_sha256": master_sha256,
            "timestamp_utc": ts_utc,
        }

    def execute_pipeline(self, payload: Dict[str, Any], current_vram_gb: float = 14.2) -> Dict[str, Any]:
        try:
            s1 = self._phase1_ingress(payload)
            s2 = self._phase2_staging(current_vram_gb=current_vram_gb)
            s3 = self._phase3_compute(s1)
            s4 = self._phase4_governance(s1["file_name"], s3)
            return {
                "status": "AUTOCAD_COMPONENT_SUCCESS",
                "damping_scalar": s3["damping_scalar"],
                "component_count": s3["component_count"],
                "bom_items": s3["bom_items"],
                "max_kernel_latency_us": s3["max_kernel_latency_us"],
                "vram_headroom_gb": s2["vram_status"]["headroom_gb"],
                "zdr_verified": s4["zdr_verified"],
                "residual_mb": s4["residual_mb"],
                "worm_receipt": s4["worm_receipt"],
            }
        except Exception as exc:
            # Fail-safe ZDR purge even upon circuit breaker trip
            zdr_emergency = self.microkernel.execute_2pass_zdr_wipe(self.scratchpad)
            return {
                "status": "CIRCUIT_BREAKER_TRIPPED",
                "error_type": type(exc).__name__,
                "error_detail": str(exc),
                "zdr_verified": zdr_emergency.verified_zero,
                "residual_mb": zdr_emergency.residual_mb,
            }
