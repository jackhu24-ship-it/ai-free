# -*- coding: utf-8 -*-
from typing import Dict, Any, List

class FMVLAMemoryEngine:
    """FM-VLA Force-based Memory & Active Compliance Engine."""
    def __init__(self, memory_horizon: int = 32):
        self.memory_horizon = memory_horizon

    def evaluate_force_memory(self, torque_history: List[float], predicted_action: List[float]) -> Dict[str, Any]:
        mean_torque = sum(torque_history[-8:]) / max(len(torque_history[-8:]), 1) if torque_history else 20.0
        action_intensity = sum(predicted_action[:4]) if predicted_action else 1.0

        predicted_impact = mean_torque * 0.85 + action_intensity * 4.2
        # Contact-rich compliance status
        compliance_mode = "RIGID" if predicted_impact > 85.0 else "COMPLIANT"

        return {
            "predicted_impact_torque": round(predicted_impact, 2),
            "compliance_mode": compliance_mode,
            "memory_slots_active": min(len(torque_history), self.memory_horizon)
        }
