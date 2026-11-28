# -*- coding: utf-8 -*-
class ThermalEngine:
    def __init__(self):
        self.max_temp = 75.0
        self.meltdown_vram = 50.0

    def evaluate_thermal(self, core_temp: float, vram_gb: float) -> dict:
        if vram_gb >= self.meltdown_vram or core_temp >= 95.0:
            return {"action": "ESTOP", "damping": 1.35, "reason": "VRAM >= 50GB or Temp >= 95C Hard E-STOP Triggered"}
        if core_temp > self.max_temp:
            return {"action": "ACTIVE_THROTTLE", "damping": 1.35, "reason": "Core Temp Threshold Exceeded (>75C)"}
        return {
            "action": "NOMINAL_EXECUTION",
            "damping": 1.00,
            "reason": "Thermal equilibrium maintained via passive cooling"
        }
