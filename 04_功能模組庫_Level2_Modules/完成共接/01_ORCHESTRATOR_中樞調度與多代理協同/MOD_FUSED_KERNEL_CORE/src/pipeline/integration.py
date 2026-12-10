# -*- coding: utf-8 -*-
"""PHANToM Grid - Core Pipeline Integration.

Module ID: PG-MOD-FUSED-CORE
"""

from typing import Any, Dict

from ..engine.runner import PhantomModuleRunner


class FusedCorePipeline:
    """High-level pipeline integrating Phase 1 through Phase 4 with WORM audit logging."""

    def __init__(self, device: str = "cuda"):
        self.runner = PhantomModuleRunner(device=device)

    def run_pipeline(self, tensor_input: Any) -> Dict[str, Any]:
        """Execute pipeline and return tensor output alongside WORM audit receipt."""
        output = self.runner.execute(tensor_input)
        return {
            "output": output,
            "receipt": self.runner.last_receipt,
            "zdr_residual_mb": self.runner.zdr_residual_mb,
        }
