# -*- coding: utf-8 -*-
"""PHANToM Grid - Fused Kernel Operator.

Module ID: PG-MOD-FUSED-CORE
Implements 1.35x rigid geometric damping fusion operator with PyTorch / NumPy fallback.
"""

from typing import Any


class FusedKernelOperator:
    """Fused compute kernel applying 1.35x rigid damping."""

    def __init__(self, damping_factor: float = 1.35):
        self.damping_factor = damping_factor

    def forward(self, x: Any) -> Any:
        """Apply fused multiply with damping factor."""
        # PyTorch Tensor check
        if hasattr(x, "mul"):
            return x.mul(self.damping_factor)
        # NumPy or pure list/numeric fallback
        if hasattr(x, "__mul__"):
            return x * self.damping_factor
        raise TypeError(f"[FUSED KERNEL ERROR] Unsupported tensor type: {type(x)}")
