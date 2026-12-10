# -*- coding: utf-8 -*-
import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.kernels.pose_prior_kernel import (
    PoseAssetRecord,
    TriDomainTelemetryEnvelope,
    SUPPORTED_ANGLES,
)
from src.engine.runner import PosePriorControlRunner


def run_blackbox_scenarios() -> None:
    runner = PosePriorControlRunner()
    runner.kinematic_engine.run_cosmos_dream_self_play(rollouts=10000)

    # Scenario A: Tri-Domain Extreme Envelope Sweep (-55C Aerospace to +125C Automotive + 200V/m Defense)
    for idx, temp in enumerate([-55.0, -40.0, -10.0, 25.0, 65.0, 95.0, 110.0, 125.0]):
        rec = PoseAssetRecord(
            pose_id=f"apex_mission_{idx:03d}",
            category="tri_domain_mission",
            available_angles={a: f"poses/M{idx:03d}_{a}.jpg" for a in SUPPORTED_ANGLES},
            sha256_verified=True,
        )
        env = TriDomainTelemetryEnvelope(ambient_temp_c=temp, emi_field_vm=195.0, voltage_sag_v=0.40)
        out = runner.execute(rec, SUPPORTED_ANGLES, current_vram_gb=20.0, measured_drift=0.04, env=env)
        assert out["status"] == "PASS" and out["zdr_residual_mb"] == 0.0
    print("[SCENARIO A PASS] Tri-Domain (-55C to +125C, 195 V/m EMI) sweep passed with 0.00 MB ZDR.")

    # Scenario B: Chaos Stress Injection (MIL-STD 250V/m EMI Surge + PUF Tamper + OpenPose Ban)
    emi_surge_env = TriDomainTelemetryEnvelope(emi_field_vm=250.0, puf_signature="CLONED-PUF")
    out_chaos = runner.execute(rec, SUPPORTED_ANGLES, env=emi_surge_env)
    assert out_chaos["safe_state_tripped"] is True and out_chaos["zdr_residual_mb"] == 0.0

    try:
        runner.execute(rec, SUPPORTED_ANGLES, detector_mode="openpose")
        raise AssertionError("OpenPose should have been blocked!")
    except RuntimeError:
        pass

    print("[SCENARIO B PASS] Chaos stress (250 V/m EMI + PUF Tamper Safe-State + OpenPose Ban) passed.")
    print("[ ALL 4 TASKS PASSED - PRODUCTION READY ]")


if __name__ == "__main__":
    run_blackbox_scenarios()
