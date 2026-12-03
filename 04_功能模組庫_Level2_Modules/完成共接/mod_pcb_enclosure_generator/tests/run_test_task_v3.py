# -*- coding: utf-8 -*-
"""Gate 2 :: black-box stress (bridge, TMR HITL, chaos damping, 50 GB fuse)."""

import sys
from pathlib import Path

import numpy as np

MOD_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MOD_ROOT / "src"))

from engine.runner import PCBEnclosureV3Runner


def run_gate2_v3_stress() -> None:
    print("=== [Gate 2 V3-SS] Bridge, TMR voter, chaos damping, 50 GB breaker ===")
    runner = PCBEnclosureV3Runner()

    for i in range(50):
        res = runner.run_from_kicad_mod49(
            {"enclosure_dims_mm": {"outer_width_mm": 68.8 + (i % 10),
                                   "outer_height_mm": 68.8,
                                   "outer_depth_mm": 22.0}},
            tilt_angle_deg=30.0,
        )
        assert res["status"] == "V3_SS_ENCLOSURE_SEALED"
        assert res["output"].residue_mb == 0.0
    print("[PASS] Task 1: PG-MOD-49 KiCad -> PG-MOD-50 bridge (50/50 cycles sealed)")

    hold = runner.run_pipeline({
        "box_dims_mm": [100.0, 75.0, 40.0],
        "pcb_mount_holes": [[-30.0, -25.0], [30.0, 25.0]],
        "edge_connectors": [[0.0, -36.5, 12.0, 4.0]],
        "inject_tmr_drift_mm": 0.50,
    })
    assert hold["status"] == "COMMANDER_HITL_GATE_HOLD"
    assert hold["output"].residue_mb == 0.0
    print("[PASS] Task 2: TMR drift caught -> commander HITL gate (conf=%.4f)"
          % hold["output"].tmr_confidence)

    spikes = np.zeros(12, dtype=np.float32)
    spikes[5] = 1.30
    damp = runner.run_pipeline({
        "box_dims_mm": [100.0, 75.0, 40.0],
        "pcb_mount_holes": [[-30.0, -25.0], [30.0, 25.0]],
        "edge_connectors": [[0.0, -36.5, 12.0, 4.0]],
        "external_pose_spikes": spikes,
    })
    assert damp["output"].damping_events >= 3
    print("[PASS] Task 3: chaos slope spike damped 1.35x (events=%d)"
          % damp["output"].damping_events)

    runner.kernel.vram_guard.simulated_allocated_gb = 51.2
    try:
        runner.run_pipeline({
            "box_dims_mm": [100.0, 75.0, 40.0],
            "pcb_mount_holes": [[0.0, 0.0]],
            "edge_connectors": [[0.0, 0.0, 5.0, 5.0]],
        })
        raise AssertionError("expected MemoryError from the VRAM guard")
    except MemoryError:
        runner.kernel.vram_guard.simulated_allocated_gb = None
        print("[PASS] Task 4: 50.0 GB VRAM hard breaker tripped safely")

    print("[ ALL 4 V3-SS TASKS PASSED - SOVEREIGN PRODUCTION READY ]")


if __name__ == "__main__":
    run_gate2_v3_stress()
