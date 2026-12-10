# -*- coding: utf-8 -*-
"""Pure ASCII CLI entry point for SolidWorks Export Engine."""
import sys
import os

# Locate module root
cur_dir = os.path.dirname(os.path.abspath(__file__))
module_root = os.path.abspath(os.path.join(cur_dir, "..", "02_模組專區_Level2_CommonModules", "cad_modules", "MOD_SOLIDWORKS_EXPORT_ENGINE"))
sys.path.insert(0, os.path.join(module_root, "scripts"))

from export_step_glb import SolidWorksExportEngine

if __name__ == "__main__":
    target_out = r"G:\我的雲端硬碟\260803_opencode\05_商業展示專區\01_AI_具身與賽博無人機\assets"
    if not os.path.exists(target_out):
        target_out = os.path.join(module_root, "output")

    exporter = SolidWorksExportEngine(require_live=False)
    result = exporter.export_active_model(target_out, default_name="Autonomous_Drone_Motor_Mount")
    if "--json" in sys.argv:
        import json
        print(json.dumps(result, indent=2))
