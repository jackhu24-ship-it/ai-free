"""
LatentSafetyController: 33% Subspace Nullification & 66% Adaptive CFG Annealing Controller
Path: src/guards/latent_safety_controller.py
Spec: Realizes two critical neural safety boundary interventions:
1. 33% Step Semantic Subspace Nullification: Projects out forbidden/sensitive prompt vectors
   via orthogonal complement projection (v_clean = v - <v, u> u) if cosine similarity > 0.35.
2. 66% Step Adaptive CFG Annealing: Monitors L2 energy of latent space. If mean L2 > 4.5,
   performs stepped CFG scale annealing to avoid high-frequency over-exposure and color collapse.
"""

import math
from typing import Any, Dict, List, Optional, Tuple


class LatentSafetyController:
    """
    Latent Space Safety and Boundary Guardrail Controller.
    """

    def __init__(
        self,
        forbidden_cosine_threshold: float = 0.35,
        max_l2_energy_threshold: float = 4.5,
        default_cfg: float = 7.5
    ) -> None:
        self.forbidden_cosine_threshold = float(forbidden_cosine_threshold)
        self.max_l2_energy_threshold = float(max_l2_energy_threshold)
        self.default_cfg = float(default_cfg)

    def nullify_sensitive_subspace(
        self,
        latent_vector: List[float],
        sensitive_direction: List[float]
    ) -> Tuple[List[float], Dict[str, Any]]:
        """
        Intervention 1 (33% Step): Orthogonal Complement Projection.
        v_proj = v - <v, u> * u (where u is unit normalized sensitive vector).
        """
        # Ensure unit normalization of sensitive direction
        u_norm = math.sqrt(sum(x * x for x in sensitive_direction)) or 1.0
        u = [x / u_norm for x in sensitive_direction]

        v_norm = math.sqrt(sum(x * x for x in latent_vector)) or 1.0
        dot_product = sum(latent_vector[i] * u[i] for i in range(len(u)))
        cosine_sim = dot_product / v_norm

        if cosine_sim > self.forbidden_cosine_threshold:
            # Nullify component along sensitive direction
            clean_vector = [
                latent_vector[i] - dot_product * u[i]
                for i in range(len(u))
            ]
            action = "SUBSPACE_NULLIFIED"
        else:
            clean_vector = list(latent_vector)
            action = "PASS_CLEAN"

        metrics = {
            "cosine_similarity": round(cosine_sim, 4),
            "threshold": self.forbidden_cosine_threshold,
            "action": action
        }
        return clean_vector, metrics

    def compute_cfg_annealing(
        self,
        step_idx: int,
        total_steps: int,
        latent_l2_energy: float,
        current_cfg: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Intervention 2 (66% Step): Latent Energy Check & Stepped CFG Annealing.
        Prevents manifold explosion and high-frequency saturation.
        """
        cfg = current_cfg if current_cfg is not None else self.default_cfg
        check_step = int(total_steps * 0.66)

        if step_idx != check_step:
            return {
                "step": step_idx,
                "latent_l2_energy": round(latent_l2_energy, 4),
                "adjusted_cfg": cfg,
                "status": "NOMINAL"
            }

        if latent_l2_energy > self.max_l2_energy_threshold:
            # Stepped annealing: decay CFG by factor of (threshold / energy)
            decay_factor = self.max_l2_energy_threshold / latent_l2_energy
            annealed_cfg = round(max(3.0, cfg * decay_factor), 2)
            return {
                "step": step_idx,
                "latent_l2_energy": round(latent_l2_energy, 4),
                "adjusted_cfg": annealed_cfg,
                "status": "CFG_ANNEALED_STABILIZED"
            }

        return {
            "step": step_idx,
            "latent_l2_energy": round(latent_l2_energy, 4),
            "adjusted_cfg": cfg,
            "status": "PASS_CLEAN"
        }
