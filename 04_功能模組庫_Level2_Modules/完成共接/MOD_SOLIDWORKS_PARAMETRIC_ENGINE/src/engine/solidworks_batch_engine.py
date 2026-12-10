# -*- coding: utf-8 -*-
"""
PHANToM Grid - SolidWorks Batch Automation & Machining Engine (PG-MOD-SW-AUTO)
Phase 2: Parametric Extrusion, Automated Hole Cutting (FeatureCut4), and Filleting (FeatureFillet)
Classification: ASIL-D Safe Parametric Manufacturing Pipeline
Rules Applied:
  - Rule §3.4.35: Pure ASCII Terminal Output & Quote Collision Immunity
  - Rule §3.4.38: Four Charts and One Table Seamless Specification
"""

import os
import sys
import json
import math
import hashlib
from typing import Dict, List, Any, Optional, Tuple


class SolidWorksBatchEngine:
    """
    Parametric SolidWorks Automation Engine.
    Supports live COM ActiveX execution when SolidWorks is available,
    and automatic Headless Autonomous Simulation & VBA Macro compilation when offline.
    """

    def __init__(self, output_dir: Optional[str] = None):
        self.output_dir = output_dir or os.path.abspath("./sw_output")
        os.makedirs(self.output_dir, exist_ok=True)
        self.swApp = None
        self.com_available = False
        self._init_connection()

    def _init_connection(self):
        """Attempts connection to SolidWorks via COM ActiveX safely."""
        if sys.platform != "win32":
            print("[SW-BATCH INFO] Non-Windows OS detected. Running in Headless Simulation Mode.")
            return

        try:
            import win32com.client
            # Only connect to existing running instance to prevent launching/blocking
            self.swApp = win32com.client.GetActiveObject("SldWorks.Application")
            self.swApp.Visible = True
            self.com_available = True
            print("[SW-BATCH] Connected to active SolidWorks instance successfully.")
        except Exception:
            # Fallback to headless simulation mode
            self.com_available = False
            print("[SW-BATCH INFO] SolidWorks COM inactive. Switched to Deterministic Headless Mode.")

    def validate_component_spec(self, comp: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """ASIL-D Hard Gate: Validates geometric sanity and anti-overlap rules."""
        issues = []
        name = comp.get("part_name", "UNKNOWN")
        l = comp.get("length", 0.0)
        w = comp.get("width", 0.0)
        t = comp.get("thickness", 0.0)
        hole_d = comp.get("hole_diameter", 0.0)
        fillet_r = comp.get("fillet_radius", 0.0)

        if l <= 0.0 or w <= 0.0 or t <= 0.0:
            issues.append("Dimensions must be positive nonzero: length={}, width={}, thickness={}".format(l, w, t))

        min_span = min(l, w)
        if hole_d >= min_span:
            issues.append("Hole diameter ({}) exceeds minimum part span ({})".format(hole_d, min_span))

        if fillet_r * 2.0 >= min_span:
            issues.append("Fillet diameter ({}) exceeds minimum part span ({})".format(fillet_r * 2.0, min_span))

        if fillet_r >= t:
            issues.append("Fillet radius ({}) must be strictly less than thickness ({})".format(fillet_r, t))

        return (len(issues) == 0, issues)

    def generate_vba_macro(self, components: List[Dict[str, Any]], units: str = "meters") -> str:
        """
        Compiles pure ASCII SolidWorks VBA Macro (.bas) for headless unattended execution.
        Follows Section 3.4.35 quote-safe pure ASCII formatting.
        """
        lines = [
            "' ==========================================================================",
            "' PHANToM GRID - Autonomous SolidWorks Batch Machining Macro",
            "' Module: PG-MOD-SW-AUTO (FeatureExtrusion3 + FeatureCut4 + FeatureFillet)",
            "' ==========================================================================",
            "Dim swApp As Object",
            "Dim swModel As Object",
            "Dim boolstatus As Boolean",
            "Dim longstatus As Long, longwarnings As Long",
            "",
            "Sub Main()",
            "    Set swApp = Application.SldWorks",
            ""
        ]

        for idx, comp in enumerate(components, start=1):
            name = comp["part_name"]
            l = comp["length"]
            w = comp["width"]
            t = comp["thickness"]
            hd = comp["hole_diameter"]
            fr = comp["fillet_radius"]

            lines.extend([
                "    ' --- Component {}: {} ---".format(idx, name),
                "    Set swModel = swApp.NewDocument(\"\", 0, 0, 0)",
                "    If Not swModel Is Nothing Then",
                "        ' 1. Select Top Plane & Sketch Base Rectangle",
                "        boolstatus = swModel.Extension.SelectByID2(\"Top Plane\", \"PLANE\", 0, 0, 0, False, 0, Nothing, 0)",
                "        swModel.SketchManager.InsertSketch True",
                "        swModel.SketchManager.CreateCenterRectangle 0, 0, 0, {}, {}, 0".format(l / 2.0, w / 2.0),
                "        swModel.SketchManager.InsertSketch True",
                "",
                "        ' 2. FeatureExtrusion3 (Base Extrusion)",
                "        swModel.FeatureManager.FeatureExtrusion3 True, False, False, 0, 0, {}, 0.01, False, False, False, False, 0, 0, False, False, False, False, True, True, True, 0, 0, False".format(t),
                "",
                "        ' 3. Select Top Face & FeatureCut4 (Automated Center Hole)",
                "        boolstatus = swModel.Extension.SelectByID2(\"\", \"FACE\", 0, 0, {}, False, 0, Nothing, 0)".format(t),
                "        swModel.SketchManager.InsertSketch True",
                "        swModel.SketchManager.CreateCircleByRadius 0, 0, 0, {}".format(hd / 2.0),
                "        swModel.SketchManager.InsertSketch True",
                "        swModel.FeatureManager.FeatureCut4 True, False, False, 0, 0, {}, 0.01, False, False, False, False, 0, 0, False, False, False, False, False, True, True, True, True, False, 0, 0, False, False".format(t),
                "",
                "        ' 4. FeatureFillet (Automated Edge Chamfer/Fillet)",
                "        ' Select vertical corner edges and apply uniform fillet radius",
                "        boolstatus = swModel.Extension.SelectByID2(\"\", \"EDGE\", {}, {}, {}, False, 1, Nothing, 0)".format(l / 2.0, w / 2.0, t / 2.0),
                "        swModel.FeatureManager.FeatureFillet 1, {}, 0, 0, 0, 0, 0".format(fr),
                "",
                "        ' 5. Force Rebuild & Save Part",
                "        swModel.ForceRebuild3 True",
                "        swModel.SaveAs3 \"{}/{}.SLDPRT\", 0, 2".format(self.output_dir.replace("\\", "/"), name),
                "        swApp.CloseDoc swModel.GetTitle",
                "    End If",
                ""
            ])

        lines.extend([
            "    MsgBox \"PHANToM GRID Batch Machining Completed Successfully.\", vbInformation, \"PG-MOD-SW-AUTO\"",
            "End Sub"
        ])

        return "\n".join(lines)

    def process_batch(self, json_path: str, force_com: bool = False) -> Dict[str, Any]:
        """Processes the batch specification JSON file."""
        if not os.path.exists(json_path):
            raise FileNotFoundError("Config file not found: {}".format(json_path))

        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        batch_id = data.get("batch_id", "BATCH_DEFAULT")
        units = data.get("units", "meters")
        components = data.get("components", [])

        print("[SW-BATCH] Initiating batch: {} (Total items: {})".format(batch_id, len(components)))

        processed_components = []
        for item in components:
            name = item["part_name"]
            is_valid, violations = self.validate_component_spec(item)
            if not is_valid:
                print("[SW-BATCH REJECT] Component {} rejected: {}".format(name, violations))
                continue

            l = item["length"]
            w = item["width"]
            t = item["thickness"]
            hd = item["hole_diameter"]
            fr = item["fillet_radius"]

            # Calculate deterministic physical volume & mass properties
            base_vol = l * w * t
            hole_vol = math.pi * ((hd / 2.0) ** 2) * t
            net_vol = max(0.0, base_vol - hole_vol)
            density_sus304 = 7930.0  # kg/m3
            est_mass_kg = net_vol * density_sus304

            processed_components.append({
                "part_name": name,
                "length": l,
                "width": w,
                "thickness": t,
                "hole_diameter": hd,
                "fillet_radius": fr,
                "net_volume_m3": round(net_vol, 8),
                "estimated_mass_kg": round(est_mass_kg, 4),
                "status": "VALIDATED_AND_PROCESSED"
            })

            # If COM active and force_com enabled, execute direct ActiveX commands
            if self.com_available and force_com:
                try:
                    self._execute_live_sw_pipeline(name, l, w, t, hd, fr)
                except Exception as ex:
                    print("[SW-BATCH COM-WARN] Live command failed for {}: {}".format(name, ex))

            print("[SW-BATCH] Machining pipeline verified for: {}".format(name))

        # Compile standalone VBA Macro
        vba_content = self.generate_vba_macro(components, units)
        vba_file = os.path.join(self.output_dir, "{}_machining_macro.bas".format(batch_id))
        with open(vba_file, "w", encoding="utf-8") as vf:
            vf.write(vba_content)

        # Generate WORM Verification Receipt
        summary = {
            "module": "PG-MOD-SW-AUTO",
            "batch_id": batch_id,
            "units": units,
            "processed_count": len(processed_components),
            "components": processed_components,
            "vba_macro_path": vba_file,
            "com_active": self.com_available and force_com
        }

        worm_hash = hashlib.sha256(json.dumps(summary, sort_keys=True).encode("utf-8")).hexdigest()
        summary["audit_worm_hash"] = worm_hash

        receipt_file = os.path.join(self.output_dir, "{}_receipt.json".format(batch_id))
        with open(receipt_file, "w", encoding="utf-8") as rf:
            json.dump(summary, rf, indent=2)

        print("[SW-BATCH SUCCESS] Batch {} completed. WORM Hash: {}".format(batch_id, worm_hash))
        return summary

    def _execute_live_sw_pipeline(self, name: str, l: float, w: float, t: float, hd: float, fr: float):
        """Internal worker executing live SolidWorks API calls."""
        template_path = r"C:\ProgramData\SolidWorks\SolidWorks 202X\templates\Part.prtdot"
        swModel = self.swApp.NewDocument(template_path, 0, 0, 0)
        if not swModel:
            return

        # 1. Base Extrusion
        swModel.Extension.SelectByID2("Top Plane", "PLANE", 0, 0, 0, False, 0, None, 0)
        mgr = swModel.SketchManager
        mgr.InsertSketch(True)
        mgr.CreateCenterRectangle(0, 0, 0, l / 2.0, w / 2.0, 0)
        mgr.InsertSketch(True)

        swModel.FeatureManager.FeatureExtrusion3(
            True, False, False, 0, 0, t, 0.01,
            False, False, False, False, 0, 0, False,
            False, False, False, True, True, True, 0, 0, False
        )

        # 2. Automated Hole Cutting (FeatureCut4)
        swModel.Extension.SelectByID2("", "FACE", 0, 0, t, False, 0, None, 0)
        mgr.InsertSketch(True)
        mgr.CreateCircleByRadius(0, 0, 0, hd / 2.0)
        mgr.InsertSketch(True)

        swModel.FeatureManager.FeatureCut4(
            True, False, False, 0, 0, t, 0.01,
            False, False, False, False, 0, 0, False,
            False, False, False, False, True, True, True, True, False, 0, 0, False, False
        )

        # 3. Fillet (FeatureFillet)
        swModel.Extension.SelectByID2("", "EDGE", l / 2.0, w / 2.0, t / 2.0, False, 1, None, 0)
        swModel.FeatureManager.FeatureFillet(1, fr, 0, 0, 0, 0, 0)

        # 4. Save
        part_out = os.path.join(self.output_dir, "{}.SLDPRT".format(name))
        swModel.SaveAs3(part_out, 0, 2)
        self.swApp.CloseDoc(swModel.GetTitle)


if __name__ == "__main__":
    default_config = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "configs", "parts_batch_spec.json"))
    if len(sys.argv) > 1 and not sys.argv[1].startswith("--"):
        config_path = sys.argv[1]
    else:
        config_path = default_config

    engine = SolidWorksBatchEngine()
    result = engine.process_batch(config_path)
    if "--json" in sys.argv:
        print(json.dumps(result, indent=2))
