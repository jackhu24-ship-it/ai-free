"""
PHANToM Grid - PCB DRC Guard & Physical Clearance Kernel
Asserts clearance >= 0.20mm, voltage drop <= 0.5V, and 1.35x rigid damping.
"""
from typing import Dict, Any

class PcbDrcGuardKernel:
    def __init__(self, min_clearance_mm: float = 0.20, max_voltage_drop_v: float = 0.50):
        self.min_clearance_mm = min_clearance_mm
        self.max_voltage_drop_v = max_voltage_drop_v
        self.damping_scalar = 1.0

    def verify_design_rules(self, measured_clearance_mm: float, measured_drop_v: float) -> Dict[str, Any]:
        """
        Executes physical DRC assertions.
        Applies 1.35x rigid damping if clearance is marginal or trips ASIL-D on overload.
        """
        if measured_drop_v > self.max_voltage_drop_v:
            self.damping_scalar = 1.35
            raise RuntimeError(
                f"[ASIL-D VOLTAGE DROP TRIP] Drop {measured_drop_v}V exceeds {self.max_voltage_drop_v}V ceiling!"
            )

        if measured_clearance_mm < self.min_clearance_mm:
            self.damping_scalar = 1.35
            return {
                "drc_status": "DAMPED_CORRECTION_REQUIRED",
                "violations": 1,
                "damping_scalar": self.damping_scalar
            }

        return {
            "drc_status": "PASS",
            "violations": 0,
            "damping_scalar": self.damping_scalar
        }
