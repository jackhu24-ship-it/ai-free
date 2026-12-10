# -*- coding: utf-8 -*-
"""
PHANToM GRID - PG-MOD-39-TERRAIN-FLORA-DYN
Evolution Stage Engine (Evo-1 Soil Friction Calibration + Evo-3 LoRA Buffer)
Compliance: Pure ASCII per Section 3.4.24 | ASIL-D Bounded Adaptation.
"""

import json
import os
import time
from typing import Any, Dict


class TerrainEvolutionEngine:
    """Handles online mud-friction adaptation and sanitized LoRA distillation."""

    BETA_MIN = 5.0
    BETA_MAX = 45.0

    def __init__(self, state_dir: str):
        self.state_dir = state_dir
        os.makedirs(self.state_dir, exist_ok=True)
        self.calib_file = os.path.join(self.state_dir, "adaptive_terrain_params.json")
        self.lora_buffer_file = os.path.join(self.state_dir, "lora_terrain_events.jsonl")
        self.params = self._load_params()

    def _load_params(self) -> Dict[str, float]:
        if os.path.exists(self.calib_file):
            with open(self.calib_file, "r", encoding="ascii") as f:
                return json.load(f)
        return {
            "mud_decay_beta": 14.0,
            "learning_rate": 0.25,
        }

    def evolve_from_feedback(
        self,
        predicted_mu: float,
        observed_mu: float,
        max_deflection_rad: float,
        damping_scalar: float,
    ) -> Dict[str, Any]:
        residual = observed_mu - predicted_mu
        updated = False
        if abs(residual) > 0.02:
            lr = self.params["learning_rate"]
            updated_beta = self.params["mud_decay_beta"] - lr * residual * 20.0
            self.params["mud_decay_beta"] = round(
                max(self.BETA_MIN, min(self.BETA_MAX, updated_beta)), 4
            )
            with open(self.calib_file, "w", encoding="ascii", newline="\n") as f:
                json.dump(self.params, f, indent=2)
            updated = True

        recorded = (damping_scalar > 1.0) or (abs(residual) > 0.05)
        if recorded:
            event = {
                "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "module": "PG-MOD-39-TERRAIN-FLORA-DYN",
                "stimulus": {
                    "max_deflection_rad": round(max_deflection_rad, 4),
                    "mu_residual": round(residual, 4),
                },
                "reflex_action": {
                    "damping_scalar": damping_scalar,
                    "calibrated_mud_beta": self.params["mud_decay_beta"],
                },
            }
            with open(self.lora_buffer_file, "a", encoding="ascii", newline="\n") as f:
                f.write(json.dumps(event) + "\n")

        return {
            "mu_residual": round(residual, 4),
            "calibrated_mud_beta": self.params["mud_decay_beta"],
            "parameter_updated": updated,
            "lora_sample_recorded": recorded,
        }
