# -*- coding: utf-8 -*-
"""
PHANToM GRID :: PG-MOD-48-HUMANOID-SAFETY-CAGE
Level 2 Runner & Sovereign Entry Point
"""
from typing import Dict, Any
from .engine.safety_cage_engine import HumanoidSafetyCageEngine

class HumanoidSafetyCageRunner:
    def __init__(self):
        self.engine = HumanoidSafetyCageEngine()

    def execute(self, telemetry: Dict[str, Any] = None) -> Dict[str, Any]:
        if telemetry is None:
            telemetry = {
                "joint_torques": [30.0, -20.0, 45.0, -60.0, 15.0, -10.0],
                "normal_force_n": 650.0,
                "tangential_force_n": 95.0,
                "tilt_angle_deg": 4.5
            }
        return self.engine.run_safety_cycle(telemetry)

if __name__ == "__main__":
    runner = HumanoidSafetyCageRunner()
    print("[✔] Humanoid Safety Cage Execution Result:", runner.execute())
