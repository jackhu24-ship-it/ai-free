"""
Phase 2: Staging & Memory Prep
Spatial Snapping and Coordinate Staging Buffer (Dual-Engine Torch / NumPy Zero-Allocation)
"""
from typing import List, Any
import numpy as np

try:
    import torch
    HAS_TORCH = True
except ImportError:
    torch = None
    HAS_TORCH = False

try:
    from ..ingress.validator import GeometryNode
except ImportError:
    from .validator import GeometryNode


class TensorArenaBuffer:
    """Zero-allocation scratchpad arena supporting both PyTorch and high-perf NumPy."""
    def __init__(self, data: Any):
        self._data = data

    @property
    def shape(self):
        return self._data.shape

    def __getitem__(self, idx):
        sub = self._data[idx]
        if isinstance(sub, np.ndarray):
            return TensorArenaBuffer(sub)
        return sub

    def __setitem__(self, idx, val):
        self._data[idx] = val

    def zero_(self):
        """In-place ZDR wiping."""
        if hasattr(self._data, 'zero_'):
            self._data.zero_()
        else:
            self._data.fill(0.0)

    def tolist(self):
        return self._data.tolist()

    @property
    def raw(self):
        return self._data


class SpatialStagingArena:
    """Zero-allocation scratchpad arena for spatial snapping and coordinate projection."""
    def __init__(self, max_vertices: int = 10000):
        self.max_vertices = max_vertices
        if HAS_TORCH:
            self.scratch_buffer = torch.zeros((max_vertices, 3), dtype=torch.float32)
        else:
            self.scratch_buffer = np.zeros((max_vertices, 3), dtype=np.float32)
        self.active_count = 0

    def stage_nodes(self, nodes: List[GeometryNode]):
        n = len(nodes)
        if n > self.max_vertices:
            raise ValueError(f"Vertex count {n} exceeds staging arena capacity {self.max_vertices}")
        
        self.active_count = n
        for i, node in enumerate(nodes):
            self.scratch_buffer[i, 0] = node.x
            self.scratch_buffer[i, 1] = node.y
            self.scratch_buffer[i, 2] = node.z
            
        buf = self.scratch_buffer[:n]
        if HAS_TORCH:
            return buf
        return TensorArenaBuffer(buf)
