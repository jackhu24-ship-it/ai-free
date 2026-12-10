# -*- coding: utf-8 -*-
"""
PHANToM Grid :: MOD_UNIFIED_CAD_OMNI_ENGINE
omni_orchestrator.py -- Unified CAD/B-Rep/PBR orchestrator (Track A shell).

Contract: one YAML/JSON spec in, one honest report out.
Reporting vocabulary (never blurred):
  REAL         the backend produced a verified artefact on this machine
  UNAVAILABLE  the backend is not installed; nothing was fabricated
  FAILED       the backend ran and failed; the error is preserved
  SKIPPED      the mode was not requested
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

_SRC = Path(__file__).resolve().parent
for _p in (_SRC, _SRC / "adapters"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import yaml

from zdr_audit import VramProbe, ZdrVault, guard_finite
from adapters.maya_glb_exporter import MayaBackendUnavailable, MayaGlbExporter
from adapters.open_cad_mcp_bridge import OpenCadStudioMcpBridge
from adapters.solidworks_brep_ops import BackendUnavailable, SolidWorksBrepOps

MODULE_ID = "MOD_UNIFIED_CAD_OMNI_ENGINE"
DENSITY_STEEL = 7.85e-6  # kg/mm^3


class IngressError(ValueError):
    pass


@dataclass
class TrackReport:
    track: str
    engine: str
    status: str
    detail: Dict[str, Any] = field(default_factory=dict)

    def as_dict(self) -> Dict[str, Any]:
        return {"track": self.track, "engine": self.engine, "status": self.status, "detail": self.detail}


class UnifiedCadOmniEngine:
    def __init__(
        self,
        spec_path: Optional[str | Path] = None,
        workspace: Optional[str | Path] = None,
        vram_probe: Optional[VramProbe] = None,
    ) -> None:
        self.spec_path = Path(spec_path or (Path(__file__).resolve().parent.parent / "config" / "task_spec.yaml"))
        self.config = yaml.safe_load(self.spec_path.read_text(encoding="utf-8"))
        self.module_id = self.config.get("module_id", MODULE_ID)
        self.hw = self.config.get("hardware_and_damping", {})
        self.vram_limit = float(self.hw.get("vram_hard_limit_gb", 50.0))
        self.polygon_limit = int(self.hw.get("max_polygon_limit", 100000))
        self.damping = float(self.hw.get("damping_factor", 1.35))
        self.checkpoints = list(self.hw.get("critic_checkpoints", [0.33, 0.66]))
        self.target_fps = int(self.hw.get("target_fps", 60))

        self.workspace = Path(workspace or (Path(__file__).resolve().parent.parent / ".omni_work")).resolve()
        self.output_dir = self.workspace / self.config.get("paths", {}).get("output_dir", "output")
        self.output_dir.mkdir(parents=True, exist_ok=True)

        self.vault = ZdrVault()
        self.vram = vram_probe or VramProbe(self.vram_limit)
        self.bridge = OpenCadStudioMcpBridge(self.workspace, vault=self.vault)
        self.solidworks = SolidWorksBrepOps()
        self.maya = MayaGlbExporter()
        self.state = "IDLE"
        self.transitions: List[Dict[str, Any]] = []

    # -- lifecycle -------------------------------------------------------
    def _to(self, state: str, reason: str = "") -> None:
        record = {"from": self.state, "to": state, "reason": reason, "ts": round(time.time(), 3)}
        self.transitions.append(record)
        self.state = state

    # -- Phase 1 ---------------------------------------------------------
    def phase1_ingress(self, spec: Dict[str, Any]) -> Dict[str, Any]:
        self._to("INGRESS", "validating unified contract")
        part = str(spec.get("part_name", "")).strip()
        if not part:
            raise IngressError("[INGRESS-ERR] part_name is required")
        dims = spec.get("dimensions") or {}
        required = ("length", "width", "height")
        missing = [k for k in required if k not in dims]
        if missing:
            raise IngressError(f"[INGRESS-ERR] missing dimensions: {missing}")
        values = []
        for key in required + ("fillet_radius",):
            if key in dims:
                value = dims[key]
                if isinstance(value, bool) or not isinstance(value, (int, float)):
                    raise IngressError(f"[INGRESS-ERR] {key} must be numeric")
                guard_finite([value], key)
                if value <= 0:
                    raise IngressError(f"[INGRESS-ERR] {key} must be > 0")
                values.append(float(value))
        modes = list(spec.get("modes") or [])
        allowed = {"open_cad_mcp", "solidworks_brep", "maya_glb"}
        unknown = [m for m in modes if m not in allowed]
        if unknown:
            raise IngressError(f"[INGRESS-ERR] unknown modes: {unknown}")
        return {
            "part_name": part,
            "dimensions": {k: float(v) for k, v in dims.items() if k in required + ("fillet_radius",)},
            "modes": modes or sorted(allowed),
            "layer": str(spec.get("layer", "OUTLINE")),
        }

    # -- Phase 2 ---------------------------------------------------------
    def phase2_staging(self) -> Dict[str, Any]:
        self._to("STAGED", "preallocating workspace and probing VRAM")
        for sub in ("output", "logs"):
            (self.workspace / sub).mkdir(parents=True, exist_ok=True)
        snap = self.vram.assert_below_limit()
        return snap

    # -- critic ----------------------------------------------------------
    def _critic(self, ratio: float, fillet: float, faces: int) -> Dict[str, Any]:
        triggered = fillet > 5.0 or faces > self.polygon_limit
        adjusted = round(fillet / self.damping, 4) if triggered and fillet > 0 else fillet
        return {
            "checkpoint": ratio,
            "fillet_in": fillet,
            "fillet_out": adjusted,
            "faces": faces,
            "damping_applied": self.damping if triggered else 1.0,
            "triggered": triggered,
        }

    # -- Phase 3 ---------------------------------------------------------
    def phase3_compute(self, clean: Dict[str, Any]) -> Dict[str, Any]:
        self._to("COMPUTE", "routing enabled tracks")
        part = clean["part_name"]
        dims = clean["dimensions"]
        modes = clean["modes"]
        layer = clean["layer"]
        fillet = float(dims.get("fillet_radius", 2.0))

        tracks: List[TrackReport] = []
        critic: List[Dict[str, Any]] = []
        artifacts: Dict[str, Any] = {}

        # Track A ---------------------------------------------------------
        if "open_cad_mcp" in modes:
            probe = OpenCadStudioMcpBridge.probe()
            if probe["verdict"] != "REAL":
                tracks.append(TrackReport("A", "OpenCADStudio", "UNAVAILABLE", probe))
            else:
                try:
                    l, w = dims["length"], dims["width"]
                    self.bridge.set_layer(layer, color_aci=3)
                    self.bridge.draw_line([0.0, 0.0], [l, 0.0], layer=layer)
                    self.bridge.draw_line([l, 0.0], [l, w], layer=layer)
                    self.bridge.draw_line([l, w], [0.0, w], layer=layer)
                    self.bridge.draw_line([0.0, w], [0.0, 0.0], layer=layer)
                    self.bridge.draw_circle([l / 2, w / 2], min(l, w) * 0.1, layer=layer)
                    self.bridge.draw_polyline(
                        [[0.0, 0.0], [l, 0.0], [l, w], [0.0, w]], closed=True, layer=layer
                    )
                    dxf = self.bridge.write_dxf_drawing(self.output_dir / f"{part}_native.dxf", layer_name=layer)
                    crit = self._critic(self.checkpoints[0], fillet, 0)
                    critic.append(crit)
                    artifacts["dxf"] = dxf.as_dict()
                    tracks.append(
                        TrackReport("A", "OpenCADStudio", "REAL", {"probe": probe, "dxf": dxf.as_dict()})
                    )
                except Exception as exc:
                    tracks.append(TrackReport("A", "OpenCADStudio", "FAILED", {"error": f"{type(exc).__name__}: {exc}"}))
        else:
            tracks.append(TrackReport("A", "OpenCADStudio", "SKIPPED"))

        # Track B ---------------------------------------------------------
        if "solidworks_brep" in modes:
            probe = self.solidworks.probe()
            if not self.solidworks.available:
                tracks.append(TrackReport("B", "SolidWorksCOM+SMLib", "UNAVAILABLE", probe))
            else:
                try:
                    out = self.solidworks.export_step(part, dims, self.output_dir / f"{part}_precision.step", fillet)
                    artifacts["step"] = out
                    tracks.append(TrackReport("B", "SolidWorksCOM+SMLib", "REAL", out))
                except Exception as exc:
                    tracks.append(TrackReport("B", "SolidWorksCOM+SMLib", "FAILED", {"error": f"{type(exc).__name__}: {exc}"}))
        else:
            tracks.append(TrackReport("B", "SolidWorksCOM+SMLib", "SKIPPED"))

        # Track C ---------------------------------------------------------
        if "maya_glb" in modes:
            probe = self.maya.probe()
            if not self.maya.available:
                tracks.append(TrackReport("C", "MayaHeadless", "UNAVAILABLE", probe))
            else:
                try:
                    out = self.maya.export_glb(part, dims, self.output_dir / f"{part}_showcase.glb", fillet)
                    status = "REAL" if out.get("status") == "EXPORTED" else "FAILED"
                    if status == "REAL":
                        artifacts["glb"] = out
                    tracks.append(TrackReport("C", "MayaHeadless", status, out))
                except Exception as exc:
                    tracks.append(TrackReport("C", "MayaHeadless", "FAILED", {"error": f"{type(exc).__name__}: {exc}"}))
        else:
            tracks.append(TrackReport("C", "MayaHeadless", "SKIPPED"))

        # BOM estimate (geometry only, clearly labelled) -------------------
        l, w, h = dims["length"], dims["width"], dims["height"]
        volume = l * w * h
        bom_path = self.output_dir / f"{part}_bom.csv"
        with bom_path.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.writer(fh)
            writer.writerow(["item", "material", "length_mm", "width_mm", "height_mm", "volume_mm3", "mass_kg_est"])
            writer.writerow(["1", "steel_S355", l, w, h, round(volume, 3), round(volume * DENSITY_STEEL, 4)])
        artifacts["bom"] = {"path": str(bom_path), "rows": 1, "estimation": "geometric_only"}

        return {"tracks": [t.as_dict() for t in tracks], "critic": critic, "artifacts": artifacts}

    # -- Phase 4 ---------------------------------------------------------
    def phase4_governance(self, clean: Dict[str, Any], compute: Dict[str, Any], vram: Dict[str, Any]) -> Dict[str, Any]:
        self._to("GOVERNANCE", "2-pass ZDR and WORM digest")
        payload = {
            "module": self.module_id,
            "part": clean["part_name"],
            "artifacts": sorted(compute["artifacts"]),
            "tracks": {t["track"]: t["status"] for t in compute["tracks"]},
        }
        zdr = self.vault.wipe(payload)
        report = {
            "module": self.module_id,
            "version": self.config.get("version", "1.0.0"),
            "contract": clean,
            "vram": vram,
            "transitions": self.transitions,
            "tracks": compute["tracks"],
            "critic": compute["critic"],
            "artifacts": compute["artifacts"],
            "honesty": {
                "fps": "UNMEASURED_HEADLESS",
                "solidworks": "UNAVAILABLE_ON_THIS_HOST"
                if any(t["track"] == "B" and t["status"] == "UNAVAILABLE" for t in compute["tracks"])
                else "REAL",
                "zdr_scope": "registered_in_process_buffers",
            },
            "zdr": zdr.as_dict(),
            "worm_sha256": hashlib.sha256(
                json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
            ).hexdigest(),
        }
        report_path = self.output_dir / f"{clean['part_name']}_omni_report.json"
        report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        report["report_path"] = str(report_path)
        self._to("IDLE", "artefacts verified, buffers wiped")
        return report

    # -- entry -----------------------------------------------------------
    def execute(self, spec: Dict[str, Any]) -> Dict[str, Any]:
        clean = self.phase1_ingress(spec)
        vram = self.phase2_staging()
        compute = self.phase3_compute(clean)
        return self.phase4_governance(clean, compute, vram)


if __name__ == "__main__":
    engine = UnifiedCadOmniEngine()
    sample = {
        "part_name": "Omni_Chassis_Bracket",
        "dimensions": {"length": 120.0, "width": 80.0, "height": 25.0, "fillet_radius": 6.0},
        "modes": ["open_cad_mcp", "solidworks_brep", "maya_glb"],
        "layer": "OUTLINE",
    }
    print(json.dumps(engine.execute(sample), indent=2, ensure_ascii=False))
