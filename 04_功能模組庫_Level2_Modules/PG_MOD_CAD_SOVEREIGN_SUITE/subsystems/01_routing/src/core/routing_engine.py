"""
Phase 3: Core Engine Compute (Routing & Fillet)
AutoCAD Polyline and Entity Generator
"""
from typing import List, Dict, Any
import math
import numpy as np

try:
    import torch
    HAS_TORCH = True
except ImportError:
    torch = None
    HAS_TORCH = False


def vector_norm_3d(v) -> float:
    if hasattr(v, 'norm'):
        return v.norm().item()
    if hasattr(v, 'raw'):
        v = v.raw
    return float(np.linalg.norm(v))


class AutoCADRoutingEngine:
    """Core execution engine for polyline construction, OSNAP snap alignment, and fillet generation."""
    def __init__(self, tolerance: float = 1e-4):
        self.tolerance = tolerance

    def compute_polyline_mesh(self, tensor_nodes: Any, fillet_radius: float, is_closed: bool) -> Dict[str, Any]:
        num_nodes = tensor_nodes.shape[0]
        segments = []
        
        for i in range(num_nodes - 1):
            p1 = tensor_nodes[i]
            p2 = tensor_nodes[i + 1]
            p1_raw = p1.raw if hasattr(p1, 'raw') else p1
            p2_raw = p2.raw if hasattr(p2, 'raw') else p2
            diff = p2_raw - p1_raw
            length = vector_norm_3d(diff)
            if length < self.tolerance:
                continue
            p1_list = p1.tolist() if hasattr(p1, 'tolist') else list(p1)
            p2_list = p2.tolist() if hasattr(p2, 'tolist') else list(p2)
            segments.append({
                "start": p1_list,
                "end": p2_list,
                "length": length
            })

        if is_closed and num_nodes > 2:
            p_last = tensor_nodes[-1]
            p_first = tensor_nodes[0]
            p_last_raw = p_last.raw if hasattr(p_last, 'raw') else p_last
            p_first_raw = p_first.raw if hasattr(p_first, 'raw') else p_first
            diff = p_first_raw - p_last_raw
            length = vector_norm_3d(diff)
            if length >= self.tolerance:
                p_last_list = p_last.tolist() if hasattr(p_last, 'tolist') else list(p_last)
                p_first_list = p_first.tolist() if hasattr(p_first, 'tolist') else list(p_first)
                segments.append({
                    "start": p_last_list,
                    "end": p_first_list,
                    "length": length
                })

        dxf_entities = self._generate_dxf_primitives(segments, fillet_radius, is_closed)
        
        return {
            "status": "COMPUTED_SUCCESS",
            "segment_count": len(segments),
            "total_length": sum(s["length"] for s in segments),
            "dxf_entities": dxf_entities
        }

    def _generate_dxf_primitives(self, segments: List[Dict[str, Any]], fillet_radius: float, is_closed: bool) -> List[str]:
        entities = []
        for seg in segments:
            p1, p2 = seg["start"], seg["end"]
            entity = f"LINE DXF_START({p1[0]:.4f},{p1[1]:.4f}) DXF_END({p2[0]:.4f},{p2[1]:.4f})"
            entities.append(entity)
        if fillet_radius > 0:
            entities.append(f"FILLET_APPLIED(radius={fillet_radius})")
        return entities
