"""
FixedSevenFileModuleScaffolder - Seven-File Fixed Lock Engine
Implementation derived from '隨時候命的指揮所小幫手.pdf'.
Features:
- Locks single module generation to EXACTLY 7 standardized files.
- Zero architecture debt: Fixed shelf paths prevent directory pollution.
- Outputs:
  1. docs/specs/{name}_spec.md
  2. src/engine/kernels/{name}_kernel.py
  3. src/engine/modules/{name}.py
  4. tests/closure/test_{name}_closure.py
  5. src/engine/pipeline/{name}_integration.py
  6. src/governance/{name}_zdr_audit.py
  7. configs/tasks/{name}_task_spec.yaml
"""

import os
from typing import Dict, List, Any

class FixedSevenFileModuleScaffolder:
    def __init__(self, workspace_root: str = "."):
        self.workspace_root = workspace_root

    def get_standard_seven_paths(self, module_name: str) -> Dict[str, str]:
        """Return the exactly locked 7 file paths for any module."""
        m = module_name.lower().replace("-", "_")
        return {
            "spec_doc": os.path.join(self.workspace_root, "docs", "specs", f"{m}_spec.md"),
            "kernel_code": os.path.join(self.workspace_root, "src", "engine", "kernels", f"{m}_kernel.py"),
            "module_class": os.path.join(self.workspace_root, "src", "engine", "modules", f"{m}.py"),
            "closure_test": os.path.join(self.workspace_root, "tests", "closure", f"test_{m}_closure.py"),
            "pipeline_integration": os.path.join(self.workspace_root, "src", "engine", "pipeline", f"{m}_integration.py"),
            "zdr_audit": os.path.join(self.workspace_root, "src", "governance", f"{m}_zdr_audit.py"),
            "task_spec_yaml": os.path.join(self.workspace_root, "configs", "tasks", f"{m}_task_spec.yaml")
        }

    def generate_scaffold(self, module_name: str, write_files: bool = False) -> Dict[str, Any]:
        """Verify or create the fixed 7 files skeleton."""
        paths = self.get_standard_seven_paths(module_name)
        created_files = []

        if write_files:
            for key, path in paths.items():
                os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
                if not os.path.exists(path):
                    with open(path, "w", encoding="utf-8") as f:
                        f.write(f"# Fixed-Lock Scaffold: {key} for {module_name}\n")
                    created_files.append(path)

        return {
            "module_name": module_name,
            "total_files": len(paths),
            "is_fixed_seven": (len(paths) == 7),
            "file_manifest": paths,
            "created_count": len(created_files)
        }
