import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from src.runner import PufTrustRunner


def test_puf_closure():
    runner = PufTrustRunner()
    # Nominal
    r1 = runner.run_pipeline(chassis_intact=True)
    assert not r1["tamper_detected"]
    assert r1["security_status"] == "PUF_VERIFIED_HARDWARE_ROOT_LOCKED"

    # Chassis breach
    r2 = runner.run_pipeline(chassis_intact=False)
    assert r2["tamper_detected"]
    assert r2["estop_triggered"]
    assert r2["zdr_verified"]
    print(" -> [PASS] PG-MOD-PUF-TRUST 4-Gate Closure Verified")


if __name__ == "__main__":
    test_puf_closure()
