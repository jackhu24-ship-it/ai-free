"""Gate 2 Dual-Scenario Black-Box Stress Test for PG-MOD-36-AUTOCAD-DOC-VAULT.

Runs against the REAL ezdxf + openpyxl + SQLite WAL + 2-Pass ZDR engine:
  - Scenario A: 20 consecutive nominal frozen CAD extraction + DXF/BOM/HTML synthesis cycles
  - Scenario B: 3 Chaos Fault Injections (Overlapping Coordinates -> 1.35x Damping,
                Missing Title Block Fields -> IntegrityGateError + ZDR, Empty Source -> E-STOP)
"""
import sys
import tempfile
from pathlib import Path

from src.kernels.integrity_gate_kernel import IntegrityGateError
from src.runner import AutoCADDocVaultRunner
from tests.test_closure import make_sample_dxf


def main() -> int:
    tmp = Path(tempfile.mkdtemp(prefix="cad_vault_bb_"))
    raw = make_sample_dxf(tmp / "golden_911976.dxf")

    # Scenario A: 20 Consecutive Golden Nominal Cycles (real ezdxf + openpyxl + 2-Pass ZDR)
    for i in range(20):
        runner = AutoCADDocVaultRunner(tmp / "vault_a", tmp / f"scratch_{i}", tmp / "audit_a")
        spec = {
            "title_block": {"project_code": "911976", "drawing_no": f"PANEL-V{i:02d}", "author": "JackHu"},
            "parts": [
                {"block": "CONN_23P", "part_no": f"PN-{1000 + i}", "x": 50, "y": 50},
                {"block": "RING_GND", "part_no": "M6-RING", "x": 150, "y": 50},
            ],
        }
        res = runner.run_pipeline([raw], spec, tmp / f"out_{i}")
        assert res["deliverables"]["post_collisions"] == 0
        assert res["deliverables"]["total_parts"] == res["deliverables"]["bom_total_qty"] == 2
        assert res["zdr"]["status"] == "ZDR_VERIFIED" and res["zdr"]["residual_bytes"] == 0
        assert not (tmp / f"scratch_{i}").exists()

    # Scenario B - Chaos 1: Overlapping Coordinates -> 1.35x Spacing Damping resolves to 0 collisions
    res_damp = AutoCADDocVaultRunner(tmp / "vault_b1", tmp / "scratch_b1", tmp / "audit_b1").run_pipeline(
        [raw],
        {
            "title_block": {"project_code": "911976", "drawing_no": "TIGHT-01", "author": "JackHu"},
            "parts": [
                {"block": "CONN_23P", "part_no": "TE-23P", "x": 80, "y": 80},
                {"block": "CONN_23P", "part_no": "TE-23P", "x": 85, "y": 80},
            ],
        },
        tmp / "out_b1",
    )
    assert res_damp["deliverables"]["damped_moves"] >= 1
    assert res_damp["deliverables"]["post_collisions"] == 0
    assert res_damp["zdr"]["residual_bytes"] == 0

    # Scenario B - Chaos 2: Missing Title Block Fields -> IntegrityGateError + guaranteed ZDR cleanup
    tripped_fields = False
    try:
        AutoCADDocVaultRunner(tmp / "vault_b2", tmp / "scratch_b2", tmp / "audit_b2").run_pipeline(
            [raw], {"title_block": {"project_code": ""}, "parts": [{"block": "A", "x": 10, "y": 10}]}, tmp / "out_b2"
        )
    except IntegrityGateError:
        tripped_fields = True
    assert tripped_fields and not (tmp / "scratch_b2").exists()

    # Scenario B - Chaos 3: Missing/Invalid Source File -> Hard E-STOP + guaranteed ZDR cleanup
    tripped_missing = False
    try:
        AutoCADDocVaultRunner(tmp / "vault_b3", tmp / "scratch_b3", tmp / "audit_b3").run_pipeline(
            [tmp / "NON_EXISTENT.dxf"],
            {"title_block": {"project_code": "911976", "drawing_no": "D0", "author": "JackHu"}, "parts": [{"block": "A", "x": 10, "y": 10}]},
            tmp / "out_b3",
        )
    except IntegrityGateError:
        tripped_missing = True
    assert tripped_missing and not (tmp / "scratch_b3").exists()

    print("[ ALL 4 GATES & 20-CYCLE + 3-CHAOS FINAL SANDBOX STRESS TESTS PASSED - 0.00MB ZDR VERIFIED ]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
