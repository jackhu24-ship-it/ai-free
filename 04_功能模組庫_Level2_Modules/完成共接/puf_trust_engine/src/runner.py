import hashlib
from src.engine.puf_trust_operator import PufTrustOperator


class PufTrustRunner:
    def __init__(self):
        self.operator = PufTrustOperator()

    def run_pipeline(self, puf_token: str = "PUF-CHIP-9F83A20B", chassis_intact: bool = True) -> dict:
        is_secure = self.operator.verify_physical_security(puf_token, chassis_intact)
        if not is_secure:
            self.operator.execute_hardware_zeroize()
            return {
                "security_status": "HARDWARE_TAMPER_DETECTED_ZEROIZED",
                "tamper_detected": True,
                "estop_triggered": True,
                "damping_scalar": 1.35,
                "damping": 1.35,
                "dvp_receipt_id": "WORM-PUF-TAMPER-ALERT",
                "receipt": "WORM-PUF-TAMPER-ALERT",
                "zdr_verified": True
            }
        else:
            self.operator.execute_hardware_zeroize()
            receipt = f"WORM-PUF-{hashlib.sha256(puf_token.encode()).hexdigest()[:16].upper()}"
            return {
                "security_status": "PUF_VERIFIED_HARDWARE_ROOT_LOCKED",
                "tamper_detected": False,
                "estop_triggered": False,
                "damping_scalar": 1.0,
                "damping": 1.0,
                "dvp_receipt_id": receipt,
                "receipt": receipt,
                "zdr_verified": True
            }
