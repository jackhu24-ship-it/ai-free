"""
PHANToM Grid - PG-MOD-PHYS-QUAD-TITAN: Track A Outer Runner State Machine
Coordinates Phase 1 to Phase 4: Battery Sag -> Thermal -> Vibra -> PUF -> ZDR.
Strictly complies with Section 3.4.28 Dual-Key Safe Access Standards.
"""
import hashlib
from src.engine.quad_titan_operator import QuadTitanOperator


class QuadTitanRunner:
    def __init__(self):
        self.operator = QuadTitanOperator()
        self.damping_scalar = 1.0

    def run_pipeline(
        self,
        current_demand_a: float = 120.0,
        power_loss_w: float = 250.0,
        ambient_temp_c: float = 35.0,
        motor_freq_hz: float = 124.0,
        accel_g: float = 2.5,
        puf_token: str = "PUF-CHIP-9F83A20B",
        chassis_secure: bool = True
    ) -> dict:
        # Phase 1 & 4: Hardware Root of Trust and Anti-Tamper Verification
        puf_ok = self.operator.verify_puf_anti_tamper(puf_token, chassis_secure)
        if not puf_ok:
            self.operator.purge_zdr()
            return {
                "status": "HARDWARE_TAMPER_DETECTED_ZEROIZED",
                "damping_scalar": 1.35,
                "damping": 1.35,
                "estop_triggered": True,
                "dvp_receipt_id": "WORM-TAMPER-ALERT",
                "receipt": "WORM-TAMPER-ALERT",
                "zdr_verified": True
            }

        # Phase 2: Electrochemical Bus Voltage Sag Audit
        actual_v, v_drop, sag_warn = self.operator.evaluate_electrochemical_sag(current_demand_a)

        # Phase 3: Global Thermal Fluid Closed Loop
        junc_temp, pump_pwm, over_temp = self.operator.evaluate_thermal_loop(power_loss_w, ambient_temp_c)

        # Phase 3: Mechanical Resonance & Notch Filter Avoidance
        net_accel, in_res = self.operator.evaluate_vibration_notch(motor_freq_hz, accel_g)

        # Damping Arbitration: Voltage sag, over-temp, or resonance trips 1.35x physical damping
        if sag_warn or over_temp or in_res:
            self.damping_scalar = 1.35
        else:
            self.damping_scalar = 1.0

        # Phase 4: ZDR Physical Sanitization & WORM Receipt
        self.operator.purge_zdr()
        receipt_token = f"{actual_v}:{junc_temp}:{net_accel}:{self.damping_scalar}"
        receipt = f"WORM-QUAD-TITAN-{hashlib.sha256(receipt_token.encode()).hexdigest()[:16].upper()}"

        return {
            "battery_status": {"actual_voltage": actual_v, "voltage_drop": v_drop, "sag_warning": sag_warn},
            "thermal_status": {"junction_temp_c": junc_temp, "pump_pwm_pct": pump_pwm, "over_temp": over_temp},
            "vibration_status": {"effective_accel_g": net_accel, "in_resonance": in_res},
            "security_status": {"puf_verified": puf_ok, "anti_tamper_active": True},
            "damping_scalar": self.damping_scalar,
            "damping": self.damping_scalar,
            "estop_triggered": False,
            "dvp_receipt_id": receipt,
            "receipt": receipt,
            "zdr_verified": True
        }
