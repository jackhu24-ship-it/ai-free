import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from src.runner import VibraFatigueRunner


def test_vibra_closure():
    runner = VibraFatigueRunner()
    # Nominal non-resonant
    r1 = runner.run_pipeline(current_freq_hz=60.0, raw_accel_g=2.0)
    assert not r1["in_resonance"]
    assert r1["effective_accel_g"] == 2.0
    assert r1["damping_scalar"] == 1.0

    # Resonant frequency (124Hz in 125+/-5Hz window) -> Notch active!
    r2 = runner.run_pipeline(current_freq_hz=124.0, raw_accel_g=4.0)
    assert r2["in_resonance"]
    assert r2["effective_accel_g"] == 1.0  # 4.0 * 0.25 = 1.0G
    assert r2["damping_scalar"] == 1.35
    print(" -> [PASS] PG-MOD-VIBRA-FATIGUE 4-Gate Closure Verified")


if __name__ == "__main__":
    test_vibra_closure()
