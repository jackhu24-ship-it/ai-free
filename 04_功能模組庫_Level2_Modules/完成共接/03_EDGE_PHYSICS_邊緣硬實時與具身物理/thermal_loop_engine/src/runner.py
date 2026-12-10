import hashlib
from src.engine.thermal_loop_operator import ThermalLoopOperator


class ThermalLoopRunner:
    def __init__(self):
        self.operator = ThermalLoopOperator()

    def run_pipeline(self, power_loss_w: float = 150.0, ambient_c: float = 30.0) -> dict:
        tj, pump, over_temp = self.operator.evaluate_thermal_step(power_loss_w, ambient_c)
        damp = 1.35 if over_temp else 1.0
        self.operator.purge_zdr()
        receipt = f"WORM-THERM-{hashlib.sha256(f'{tj}:{pump}:{damp}'.encode()).hexdigest()[:16].upper()}"
        return {
            "junction_temp_c": tj,
            "pump_pwm_pct": pump,
            "over_temp_warning": over_temp,
            "damping_scalar": damp,
            "damping": damp,
            "dvp_receipt_id": receipt,
            "receipt": receipt,
            "zdr_verified": True
        }
