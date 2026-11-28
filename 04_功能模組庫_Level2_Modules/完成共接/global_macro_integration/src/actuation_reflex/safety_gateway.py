# -*- coding: utf-8 -*-
from typing import Dict, Any

class SafetyActuationGateway:
    """CAN-FD / SOME-IP Actuation & ASIL-D E-STOP Safety Reflex Gateway."""
    def __init__(self, bus_id: str = "CAN-FD-01"):
        self.bus_id = bus_id

    def evaluate_reflex(self, residual_error: float, vram_gb: float) -> Dict[str, Any]:
        if vram_gb >= 50.0:
            return {
                "action": "HARD_ESTOP_BRAKE",
                "steering_correction": 0.0,
                "damping": 1.35,
                "asil_level": "ASIL-D"
            }
        
        damping = 1.35 if residual_error > 0.25 else 1.00
        action = "APPLY_STEERING_CORRECTION" if residual_error > 0.25 else "NOMINAL_CRUISE"

        return {
            "bus_id": self.bus_id,
            "action": action,
            "steering_correction": -0.15 if residual_error > 0.25 else 0.0,
            "damping": damping,
            "asil_level": "ASIL-D"
        }
