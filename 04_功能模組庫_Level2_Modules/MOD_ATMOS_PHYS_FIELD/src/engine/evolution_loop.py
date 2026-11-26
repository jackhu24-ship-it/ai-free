# -*- coding: utf-8 -*-
"""
PHANToM GRID - PG-MOD-38-ATMOS-PHYS-FIELD
Evolution Stage Engine (Evo-1 Calibration + Evo-3 LoRA Distillation Buffer)
Compliance: Pure ASCII per Section 3.4.24.
"""

import json
import os
import time
from typing import Any, Dict, Optional


class AtmosEvolutionEngine:
    ALPHA_MIN = 0.0005
    ALPHA_MAX = 0.0100

    def __init__(self, state_dir: str):
        self.state_dir = state_dir
        os.makedirs(self.state_dir, exist_ok=True)
        self.calib_file = os.path.join(self.state_dir, "adaptive_physics_params.json")
        self.lora_buffer_file = os.path.join(self.state_dir, "lora_distill_events.jsonl")
        self.params = self._load_params()

    def _load_params(self) -> Dict[str, float]:
        if os.path.exists(self.calib_file):
            with open(self.calib_file, "r", encoding="ascii") as f:
                return json.load(f)
        return {
            "rain_scatter_alpha": 0.0025,
            "hydro_decay_beta": 18.0,
            "learning_rate": 0.05,
        }

    def evolve_from_feedback(
        self,
        predicted_transmittance: float,
        observed_transmittance: float,
        max_wind_ms: float,
        damping_scalar: float = 1.0,
        damping_applied: Optional[float] = None,
    ) -> Dict[str, Any]:
        if damping_applied is not None:
            damping_scalar = damping_applied
        residual = observed_transmittance - predicted_transmittance
        calibrated = False
        if abs(residual) > 0.02:
            lr = self.params["learning_rate"]
            updated_alpha = self.params["rain_scatter_alpha"] - lr * residual * 0.01
            clamped_alpha = max(self.ALPHA_MIN, min(self.ALPHA_MAX, updated_alpha))
            self.params["rain_scatter_alpha"] = round(clamped_alpha, 6)
            with open(self.calib_file, "w", encoding="ascii", newline="\n") as f:
                json.dump(self.params, f, indent=2)
            calibrated = True

        recorded = (damping_scalar > 1.0) or (abs(residual) > 0.05)
        if recorded:
            sample = {
                "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "module_id": "PG-MOD-38-ATMOS-PHYS-FIELD",
                "module": "PG-MOD-38-ATMOS-PHYS-FIELD",
                "stimulus": {
                    "max_wind_ms": round(max_wind_ms, 3),
                    "transmittance_residual": round(residual, 5),
                },
                "reflex_target": {
                    "damping_scalar": damping_scalar,
                    "calibrated_alpha": self.params["rain_scatter_alpha"],
                },
                "reflex_action": {
                    "damping_factor": damping_scalar,
                    "calibrated_alpha": self.params["rain_scatter_alpha"],
                },
            }
            with open(self.lora_buffer_file, "a", encoding="ascii", newline="\n") as f:
                f.write(json.dumps(sample) + "\n")

        return {
            "residual_error": round(residual, 5),
            "calibrated_alpha": self.params["rain_scatter_alpha"],
            "parameter_updated": calibrated,
            "lora_sample_recorded": recorded,
        }
