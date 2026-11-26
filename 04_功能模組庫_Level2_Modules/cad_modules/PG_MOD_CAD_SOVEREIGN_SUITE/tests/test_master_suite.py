"""
Unit Closure & ASIL-D Defense Verification for PG_MOD_CAD_SOVEREIGN_SUITE
Tests 4 subsystems and end-to-end master pipeline integration.
"""
import pytest
import os
import tempfile
from ..pipeline.cad_master_pipeline import CADSovereignMasterPipeline


@pytest.fixture
def sample_dataset():
    return {
        "title_block": {
            "drawing_name": "PG-SOVEREIGN-CHASSIS-WIRE-ASSY",
            "project_code": "PRJ-2026-TITAN",
            "scale": "1:20",
            "revision": "Rev.D",
            "units": "mm",
            "designer": "Jack Hu",
            "approver": "Commander Xiaomi"
        },
        "layers": ["0_OUTLINE", "0_CENTER", "0_DIM", "0_HATCH", "MECH_BODY"],
        "model_entity_count": 2840,
        "layouts": ["A2_Full_Assembly", "A3_Section_A_B"],
        "section_cuts": ["A-A", "B-B"],
        "callouts": ["A-A", "B-B"],
        "technical_notes": [
            "1. Material: Structural Alloy Steel 42CrMo4.",
            "2. Surface Finish: Ra 1.6 um, Ra 0.4 um on bearing journals.",
            "3. General Tolerance: ISO 2768-mK.",
            "4. Fits: 50H7/g6 (Clearance), 20H7/k6 (Transition), 35H7/p6 (Interference).",
            "5. GD&T: [Position | 0.05(M) | A | B | C], [Perpendicularity | 0.02 | A], [Flatness | 0.01]."
        ],
        "balloon_ids": [1, 2, 3],
        "bom_ids": [1, 2, 3]
    }


def test_master_pipeline_end_to_end_execution(sample_dataset):
    with tempfile.TemporaryDirectory() as tmp_dir:
        pipeline = CADSovereignMasterPipeline(output_dir=tmp_dir)
        receipt = pipeline.run_end_to_end_audit(sample_dataset)

        assert receipt["suite_id"] == "PG-MOD-CAD-SOVEREIGN-SUITE"
        assert receipt["status"] == "ASIL_D_PIPELINE_SUCCESS"
        assert receipt["security"]["zdr_status"] == "CLEARED (0.00MB Residual)"
        assert len(receipt["master_worm_seal"]) == 64

        # Verify Stage 1
        st1 = receipt["stages"]["stage1_inspection"]
        assert st1["overall_status"] == "PASSED_ASIL_D_INSPECTION"
        assert st1["fits_count"] == 3
        assert st1["gdt_frames_count"] == 3

        # Verify Stage 4
        st4 = receipt["stages"]["stage4_layout_export"]
        assert st4["jobs_processed"] == 1
        assert st4["safety_checks"]["display_locked_enforced"] is True
        assert st4["safety_checks"]["defpoints_layer_enforced"] is True
        assert os.path.exists(st4["generated_files"]["lisp"])
        assert os.path.exists(st4["generated_files"]["script"])

        # Verify Stage 5 (119-Wire Schedule Table & Rule 96 AST Audit)
        st5 = receipt["stages"]["stage5_wire_schedule"]
        assert st5["routed_standard_wires"] == 108
        assert st5["spare_wires"] == 11
        assert st5["total_wires"] == 119
        assert st5["rule96_ast_pass"] is True
        assert st5["adhoc_patches_detected"] == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
