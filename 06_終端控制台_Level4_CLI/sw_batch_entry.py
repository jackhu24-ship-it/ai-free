# -*- coding: utf-8 -*-
"""Pure ASCII CLI entry point for SolidWorks Batch Engine."""
import sys
import os

# Locate module root
cur_dir = os.path.dirname(os.path.abspath(__file__))
module_root = os.path.abspath(os.path.join(cur_dir, "..", "02_模組專區_Level2_CommonModules", "cad_modules", "MOD_SOLIDWORKS_PARAMETRIC_ENGINE"))
sys.path.insert(0, os.path.join(module_root, "src", "engine"))

from solidworks_batch_engine import SolidWorksBatchEngine

if __name__ == "__main__":
    default_config = os.path.join(module_root, "configs", "parts_batch_spec.json")
    config_path = default_config
    if len(sys.argv) > 1 and not sys.argv[1].startswith("--"):
        config_path = sys.argv[1]

    engine = SolidWorksBatchEngine()
    result = engine.process_batch(config_path)
    if "--json" in sys.argv:
        import json
        print(json.dumps(result, indent=2))
