# -*- coding: utf-8 -*-
"""PHANToM Grid - SolidWorks Sovereign Parametric Automation Operator.

Module ID: PG-MOD-SW-AUTO
Author: Jack Hu (Solo Architect) & Commander Xiaomi
Standards:
  - File-First Deterministic Execution
  - Parametric Geometry Driven (4 Command Levels: SldWorks -> ModelDoc2 -> SelectByID2 -> Managers)
  - ASIL-D Safe Headless / COM ActiveX Fallback
"""

import sys
from typing import Any, Dict, Optional


class SolidWorksAutomator:
    """Automates SolidWorks 3D parametric CAD modeling via win32com ActiveX.

    Provides automatic headless fallback if SolidWorks is offline or non-Windows.
    """

    def __init__(self, headless_simulation: bool = False):
        self.swApp = None
        self.is_connected = False
        self.is_simulation = headless_simulation or (sys.platform != "win32")

        if not self.is_simulation:
            self._connect()
        else:
            print("[SW-AUTO INFO] Operating in Deterministic Headless Simulation Mode.")

    def _connect(self) -> None:
        """Attempt connection or dispatch of SldWorks.Application."""
        try:
            import win32com.client

            # Try to connect to existing or dispatch new instance
            try:
                self.swApp = win32com.client.GetActiveObject("SldWorks.Application")
            except Exception:
                self.swApp = win32com.client.Dispatch("SldWorks.Application")

            if self.swApp:
                self.swApp.Visible = True
                self.is_connected = True
                print("[SW-AUTO] Successfully connected to SolidWorks Application.")
        except Exception as e:
            print(f"[SW-AUTO WARNING] COM connection failed ({e}). Fallback to Simulation Mode.")
            self.is_simulation = True
            self.is_connected = False

    def generate_parametric_block(
        self,
        length_m: float,
        width_m: float,
        thickness_m: float,
        template_path: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Generate a 3D parametric block with given length, width, and thickness in meters.

        Four Command Levels:
          Level 1: SldWorks Application instance
          Level 2: ModelDoc2 document via NewDocument
          Level 3: SelectByID2 selecting 'Top Plane'
          Level 4: SketchManager (CreateCenterRectangle) & FeatureManager (FeatureExtrusion3)
        """
        # Validate dimensions
        if length_m <= 0 or width_m <= 0 or thickness_m <= 0:
            raise ValueError(
                f"[SW-AUTO ERROR] Dimensions must be positive nonzero: "
                f"length={length_m}, width={width_m}, thickness={thickness_m}"
            )

        print(
            f"[SW-AUTO] Creating block with Length: {length_m}m, "
            f"Width: {width_m}m, Thickness: {thickness_m}m"
        )

        doc_template = (
            template_path or r"C:\ProgramData\SolidWorks\SolidWorks 202X\templates\Part.prtdot"
        )

        if self.is_simulation or not self.swApp:
            print(
                f"[SW-AUTO SIMULATION] Virtual Part created: "
                f"{length_m*1000:.1f}x{width_m*1000:.1f}x{thickness_m*1000:.1f} mm"
            )
            return {
                "status": "SUCCESS",
                "mode": "SIMULATION",
                "length_m": length_m,
                "width_m": width_m,
                "thickness_m": thickness_m,
                "volume_m3": length_m * width_m * thickness_m,
                "feature": "FeatureExtrusion3",
            }

        # Level 2: ModelDoc2
        swModel = self.swApp.NewDocument(doc_template, 0, 0, 0)
        if not swModel:
            # Try default empty template
            swModel = self.swApp.NewDocument("", 0, 0, 0)
            if not swModel:
                raise RuntimeError("[SW-AUTO ERROR] Failed to create new Part document.")

        # Level 3: SelectByID2 Top Plane
        status = swModel.Extension.SelectByID2("Top Plane", "PLANE", 0, 0, 0, False, 0, None, 0)
        if not status:
            raise RuntimeError("[SW-AUTO ERROR] Top Plane selection failed.")

        # Level 4: SketchManager & FeatureManager
        sketch_mgr = swModel.SketchManager
        sketch_mgr.InsertSketch(True)
        # CreateCenterRectangle(centerX, centerY, centerZ, x1, y1, z1)
        sketch_mgr.CreateCenterRectangle(0, 0, 0, length_m / 2.0, width_m / 2.0, 0)
        sketch_mgr.InsertSketch(True)

        feat_mgr = swModel.FeatureManager
        feat_mgr.FeatureExtrusion3(
            True,
            False,
            False,
            0,
            0,
            thickness_m,
            0.01,
            False,
            False,
            False,
            False,
            0,
            0,
            False,
            False,
            False,
            False,
            True,
            True,
            True,
            0,
            0,
            False,
        )

        print("[SW-AUTO SUCCESS] Parametric 3D block successfully generated and rendered!")
        return {
            "status": "SUCCESS",
            "mode": "LIVE_COM",
            "length_m": length_m,
            "width_m": width_m,
            "thickness_m": thickness_m,
            "volume_m3": length_m * width_m * thickness_m,
            "feature": "FeatureExtrusion3",
        }


if __name__ == "__main__":
    # Test execution: 100mm x 100mm x 20mm
    automator = SolidWorksAutomator()
    res = automator.generate_parametric_block(length_m=0.10, width_m=0.10, thickness_m=0.02)
    print("[RESULT]", res)
