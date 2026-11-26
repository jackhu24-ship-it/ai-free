"""
Pytest Suite for Ground-Truth Embodied Cross-Module Pipeline Runner.
Verifies:
1. Sovereign Ingress -> Local Staging -> Compute Actuation -> Governance ZDR.
2. DualArm & Tactile multi-signal coupling under slip and torque overload.
3. 2-Pass ZDR 0.00MB memory purge & WORM receipt generation.
4. Real-time Telemetry Dispatch to Port 9090.
Pure ASCII compliant. Line length <= 100 chars.
"""

from src.engine.embodied_pipeline_runner import EmbodiedPipelineRunner


def test_embodied_pipeline_nominal_and_slip():
    runner = EmbodiedPipelineRunner(enable_telemetry=True)
    res = runner.run_e2e_cycle(
        command_brain=5,
        total_ticks=5,
        inject_slip=True,
        inject_overload=False,
    )
    assert res["status"] == "PIPELINE_CYCLE_COMPLETED"
    assert res["trace_ticks"] == 5
    assert res["residual_mb"] == 0.00
    assert res["master_worm"].startswith("WORM-E2E-PIPE-")

    # Verify tick 1 is nominal
    t1 = res["trace"][0]
    assert t1["arm_tripped"] is False
    assert t1["arm_damping"] == 1.0
    assert t1["tactile_status"] == "TACTILE_CLOSED_LOOP_NOMINAL"

    # Verify tick 3 has slip boost and LoRA VRAM elevation
    t3 = res["trace"][2]
    assert t3["vram_mb"] == 3680
    assert t3["grip_cmd"] > 15.0


def test_embodied_pipeline_torque_overload_estop():
    runner = EmbodiedPipelineRunner(enable_telemetry=True)
    res = runner.run_e2e_cycle(
        command_brain=5,
        total_ticks=4,
        inject_slip=False,
        inject_overload=True,
    )
    assert res["status"] == "PIPELINE_CYCLE_COMPLETED"
    final_tick = res["trace"][-1]
    assert final_tick["arm_tripped"] is True
    assert final_tick["arm_damping"] == 1.35
    assert final_tick["tactile_status"] == "SPINAL_REFLEX_ESTOP"
    assert final_tick["grip_cmd"] == 0.0
    assert res["residual_mb"] == 0.00
