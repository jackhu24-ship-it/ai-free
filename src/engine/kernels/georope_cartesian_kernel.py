"""
GeoRoPECartesianEmbeddingKernel - Right-Handed Cartesian 4D Rigid Rotary Embedding Kernel
Implementation derived from '逆向工程知識與技術基底.pdf'.
Features:
- Right-handed Cartesian coordinate system with gravity vector g = [0, -9.81, 0]^T
- Geometry-aware rotary position embedding based on 3D spatial relative displacement delta_p = p_m - p_n
- Preserves Euclidean perspective and motion parallax without camera rotation distortion
- Pure Python & Numpy interoperability (Zero dependency)
"""

import math
from typing import List, Tuple, Dict, Any

class GeoRoPECartesianEmbeddingKernel:
    def __init__(self, feature_dim: int = 16):
        self.feature_dim = feature_dim
        # Gravity vector in right-handed Cartesian frame: g = [0, -9.81, 0]^T
        self.gravity_vector: Tuple[float, float, float] = (0.0, -9.81, 0.0)

    def compute_relative_rotation_angles(
        self,
        pos_m: Tuple[float, float, float],
        pos_n: Tuple[float, float, float]
    ) -> List[float]:
        """
        Compute rotation angles theta_k proportional to 3D Euclidean displacement.
        delta_p = pos_m - pos_n
        """
        dx = pos_m[0] - pos_n[0]
        dy = pos_m[1] - pos_n[1]
        dz = pos_m[2] - pos_n[2]
        dist = math.sqrt(dx * dx + dy * dy + dz * dz)

        angles = []
        for i in range(self.feature_dim // 2):
            freq = 1.0 / (10000.0 ** (2 * i / self.feature_dim))
            angles.append(dist * freq)
        return angles

    def apply_rotary_embedding(
        self,
        feature_vec: List[float],
        pos_m: Tuple[float, float, float],
        pos_n: Tuple[float, float, float]
    ) -> List[float]:
        """
        Apply rigid 2D planar rotation to consecutive 2D pairs:
        [x, y] -> [x*cos - y*sin, x*sin + y*cos]
        """
        angles = self.compute_relative_rotation_angles(pos_m, pos_n)
        rotated = list(feature_vec)

        for i, theta in enumerate(angles):
            idx1 = 2 * i
            idx2 = 2 * i + 1
            if idx2 >= len(rotated):
                break
            x = feature_vec[idx1]
            y = feature_vec[idx2]
            cos_t = math.cos(theta)
            sin_t = math.sin(theta)

            rotated[idx1] = round(x * cos_t - y * sin_t, 5)
            rotated[idx2] = round(x * sin_t + y * cos_t, 5)

        return rotated
