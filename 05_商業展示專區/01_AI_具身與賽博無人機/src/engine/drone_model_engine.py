# -*- coding: utf-8 -*-
from typing import Dict, Any

class DroneModelEngine:
    """Cyberpunk Drone 3D Geometry, Carbon Fiber PBR & Thruster Engine."""
    def __init__(self, model_variant: str = "PHANToM-X1"):
        self.model_variant = model_variant
        self.pbr_materials = {
            "carbon_fiber": {"roughness": 0.28, "metalness": 0.15, "anisotropy": 0.85},
            "anodized_titanium": {"roughness": 0.18, "metalness": 0.92, "color": "#1e293b"},
            "ion_thrusters": {"emission_color": "#00f0ff", "emission_intensity": 3.5},
            "sensor_glass": {"transmission": 0.95, "ior": 1.52, "roughness": 0.05}
        }

    def evaluate_flight_state(self, throttle: float = 0.5, speed_mps: float = 20.0, dynamic_jitter: float = 0.0, **kwargs) -> Dict[str, Any]:
        # Handle both throttle (0~1.0) and direct RPM inputs
        if throttle > 100.0:
            throttle_ratio = throttle / 12000.0
            actual_rpm = throttle
        else:
            throttle_ratio = throttle
            actual_rpm = throttle * 12000.0

        is_overload = throttle_ratio > 0.85 or dynamic_jitter > 0.08 or speed_mps > 45.0 or actual_rpm > 8500.0
        damping_mode = "RIGID_1.35X" if is_overload else "NOMINAL_1.00X"

        return {
            "variant": self.model_variant,
            "model": self.model_variant,
            "throttle": throttle_ratio,
            "rotor_rpm": actual_rpm,
            "speed_mps": speed_mps,
            "bay_door_open": speed_mps < 15.0 and throttle_ratio < 0.4,
            "thruster_active": throttle_ratio > 0.1,
            "damping_mode": damping_mode,
            "is_overload": is_overload,
            "thrust_output_n": round(actual_rpm * 0.014, 2)
        }
