# -*- coding: utf-8 -*-
"""Track A :: four-stage orchestrator, PG-MOD-49 bridge, WORM receipt issuer."""

from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path
from typing import Any, Dict, Optional

SRC_ROOT = Path(__file__).resolve().parents[1]
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from kernels.step_enclosure_v3_kernel import StepEnclosureV3Kernel


class PCBEnclosureV3Runner:
    MODULE_ID = "PG-MOD-50-PCB-ENCLOSURE-V3-SS"

    def __init__(self, vault_dir: Optional[Path] = None):
        if vault_dir is None:
            vault_dir = Path(__file__).resolve().parents[2] / "assets" / "audit_receipts"
        self.vault_dir = Path(vault_dir)
        self.vault_dir.mkdir(parents=True, exist_ok=True)
        self.kernel = StepEnclosureV3Kernel()

    def run_from_kicad_mod49(self, kicad_summary: Dict[str, Any],
                             tilt_angle_deg: float = 30.0) -> Dict[str, Any]:
        enc = kicad_summary["enclosure_dims_mm"]
        w = float(enc["outer_width_mm"])
        h = float(enc["outer_height_mm"])
        d = float(enc.get("outer_depth_mm", 24.0))
        hw, hh = w * 0.42, h * 0.42
        return self.run_pipeline({
            "box_dims_mm": [w, h, d],
            "tilt_angle_deg": tilt_angle_deg,
            "pcb_mount_holes": [[-hw, -hh], [hw, -hh], [hw, hh], [-hw, hh]],
            "edge_connectors": [[0.0, -h * 0.5 + 1.0, 12.0, 4.0]],
            "fit_to_board": False,
        })

    def run_pipeline(self, payload: Dict[str, Any], persist_receipt: bool = False) -> Dict[str, Any]:
        out = self.kernel.forward(
            box_dims_mm=payload.get("box_dims_mm"),
            tilt_angle_deg=float(payload.get("tilt_angle_deg", 30.0)),
            pcb_mount_holes=payload.get("pcb_mount_holes"),
            edge_connectors=payload.get("edge_connectors"),
            step_input_text=payload.get("step_input_text"),
            fit_to_board=bool(payload.get("fit_to_board", True)),
            external_pose_spikes=payload.get("external_pose_spikes"),
            inject_tmr_drift_mm=float(payload.get("inject_tmr_drift_mm", 0.0)),
            mode=str(payload.get("mode", "AUTO")),
        )
        receipt = {
            "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "module_id": self.MODULE_ID,
            "status": out.status,
            "tmr_confidence": out.tmr_confidence,
            "tensor_sha256": out.sha256_fingerprint,
            "zdr_passes": out.zdr_passes,
            "residue_mb": out.residue_mb,
            "stl_bytes": len(out.binary_stl_bytes),
            "step_bytes": len(out.step_solid_text.encode("ascii")),
        }
        receipt["worm_sha256"] = hashlib.sha256(
            json.dumps(receipt, sort_keys=True, separators=(",", ":")).encode("utf-8")
        ).hexdigest()
        if persist_receipt:
            with (self.vault_dir / "worm_audit_receipts_v3.jsonl").open("a", encoding="utf-8") as f:
                f.write(json.dumps(receipt) + "\n")
        return {"status": out.status, "output": out, "receipt": receipt}
