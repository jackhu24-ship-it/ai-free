import sys
from pathlib import Path
from typing import Dict, Any, Optional
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.kernels.module_kernel import BlossomPruningKernel, KernelConfig

class BlossomPruningRunner:
    """Track A Outer State Machine Runner."""
    def __init__(self, spec_path: Optional[Path] = None):
        sp = spec_path or (ROOT / "config" / "task_spec.yaml")
        self.config = KernelConfig.from_yaml(sp) if sp.exists() else KernelConfig()
        self.kernel = BlossomPruningKernel(self.config)

    def run_step(self, pose: np.ndarray, petals: np.ndarray, step_ratio: float = 0.0) -> Dict[str, Any]:
        return self.kernel.execute(pose, petals, step_ratio=step_ratio)
