# -*- coding: utf-8 -*-
"""Gate 1 :: white-box closure (STEP parse, dual export, BOM, 3-Pass ZDR)."""

import sys
from pathlib import Path

MOD_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MOD_ROOT / "src"))

from engine.runner import PCBEnclosureV3Runner

SAMPLE_STEP = """ISO-10303-21;
HEADER;
FILE_DESCRIPTION(('ESP32_Sensor_PCB'),'2;1');
ENDSEC;
DATA;
#1=CARTESIAN_POINT('BoardMin',(-30.0,-48.0,0.0));
#2=CARTESIAN_POINT('BoardMax',(30.0,48.0,1.6));
#3=CARTESIAN_POINT('MountHole1',(-25.0,-42.0,0.0));
#4=CARTESIAN_POINT('MountHole2',(25.0,-42.0,0.0));
#5=CARTESIAN_POINT('MountHole3',(25.0,42.0,0.0));
#6=CARTESIAN_POINT('MountHole4',(-25.0,42.0,0.0));
#7=CARTESIAN_POINT('USB_C_Port',(0.0,-47.5,2.5));
ENDSEC;
END-ISO-10303-21;
"""


def run_gate1_v3_closure() -> None:
    print("=== [Gate 1 V3-SS] Real STEP parser, dual STL/STEP export, BOM, 3-Pass ZDR ===")
    runner = PCBEnclosureV3Runner()
    res = runner.run_pipeline({"step_input_text": SAMPLE_STEP, "tilt_angle_deg": 30.0},
                             persist_receipt=True)
    out = res["output"]
    assert res["status"] == "V3_SS_ENCLOSURE_SEALED"
    assert len(out.binary_stl_bytes) == 684
    assert out.step_solid_text.startswith("ISO-10303-21;")
    assert out.bom_cost_telemetry["exposed_port_cutouts"] == 1
    assert out.bom_cost_telemetry["screw_boss_count"] == 4
    assert out.zdr_passes == ["0xaa", "0x55", "0x0"]
    assert out.residue_mb == 0.0
    print("[PASS] Gate 1: STEP -> STL(684B) + STEP solid + BOM($%.2f) + ZDR 0.00 MB"
          % out.bom_cost_telemetry["est_unit_material_usd"])


if __name__ == "__main__":
    run_gate1_v3_closure()
