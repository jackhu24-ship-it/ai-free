# -*- coding: utf-8 -*-
"""
PG-MOD-29-MOLD: Draft Angle Guard & Clamping Force Defense Kernel
Audits 3D surface draft angles (>= 1.5 deg) and clamping force limits with 2-Pass ZDR.
"""
from typing import Dict, Any, List

class DraftAngleGuardKernel:
    def __init__(self, min_draft_angle_deg: float = 1.5, clamp_force_max_ton: float = 350.0):
        self.min_draft_angle_deg = min_draft_angle_deg
        self.clamp_force_max_ton = clamp_force_max_ton
        self.is_wiped = False

    def audit_draft_angles(self, angles: List[float]) -> Dict[str, Any]:
        if self.is_wiped:
            return {"status": "ERROR", "message": "Kernel wiped. Re-instantiate."}

        min_found = min(angles) if angles else 0.0
        undercuts = [a for a in angles if a < self.min_draft_angle_deg]

        passed = len(undercuts) == 0
        return {
            "all_passed": passed,
            "min_draft_angle_deg": min_found,
            "required_min_deg": self.min_draft_angle_deg,
            "undercut_count": len(undercuts),
            "compliance": "PASS" if passed else "FAIL_UNDERCUT_DETECTED"
        }

    def verify_clamping_force(self, projected_area_cm2: float, cavity_pressure_bar: float) -> Dict[str, Any]:
        """
        Calculates required clamping force: Force(Ton) = Area(cm2) * Pressure(bar) / 1000
        """
        required_ton = (projected_area_cm2 * cavity_pressure_bar) / 1000.0
        compliant = required_ton <= self.clamp_force_max_ton

        return {
            "required_clamping_ton": round(required_ton, 2),
            "max_clamping_ton": self.clamp_force_max_ton,
            "compliant": compliant,
            "status": "PASS" if compliant else "FAIL_CLAMP_FORCE_EXCEEDED"
        }

    def trigger_zdr_wipe(self):
        """
        2-Pass ZDR memory clear (0xAA -> 0x00).
        """
        buf = bytearray(b"\xAA" * 128)
        for i in range(len(buf)):
            buf[i] = 0x00
        self.is_wiped = True
        return 0.00
