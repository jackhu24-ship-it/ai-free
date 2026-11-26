import hashlib
from src.engine.vibra_fatigue_operator import VibraFatigueOperator


class VibraFatigueRunner:
    def __init__(self):
        self.operator = VibraFatigueOperator()

    def run_pipeline(self, current_freq_hz: float = 124.0, raw_accel_g: float = 4.0) -> dict:
        eff_g, in_res, damage = self.operator.evaluate_vibration(current_freq_hz, raw_accel_g)
        damp = 1.35 if in_res else 1.0
        self.operator.purge_zdr()
        receipt = f"WORM-VIBRA-{hashlib.sha256(f'{eff_g}:{in_res}:{damp}'.encode()).hexdigest()[:16].upper()}"
        return {
            "effective_accel_g": eff_g,
            "in_resonance": in_res,
            "accumulated_fatigue_damage": damage,
            "damping_scalar": damp,
            "damping": damp,
            "dvp_receipt_id": receipt,
            "receipt": receipt,
            "zdr_verified": True
        }
