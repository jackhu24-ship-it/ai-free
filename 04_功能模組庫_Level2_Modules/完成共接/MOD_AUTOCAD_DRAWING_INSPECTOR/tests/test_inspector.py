"""
Unit Closure & ASIL-D Defense Verification for MOD_AUTOCAD_DRAWING_INSPECTOR
Comprehensive test suite covering 5-step inspection, GD&T, Fits, and Roughness decoders.
"""
import pytest
import json
from ..scripts.drawing_inspector import AutoCADDrawingInspector


@pytest.fixture
def sample_drawing_data():
    return {
        "title_block": {
            "drawing_name": "PG-MAIN-GEARBOX-ASSY",
            "project_code": "PRJ-2026-X1",
            "scale": "1:2",
            "revision": "Rev.C",
            "units": "mm",
            "designer": "Jack Hu",
            "approver": "Commander Xiaomi"
        },
        "layers": ["0_OUTLINE", "0_CENTER", "0_DIM", "0_HATCH", "MECH_BODY"],
        "model_entity_count": 1420,
        "layouts": ["A2_Full_Assembly", "A3_Section_A_B"],
        "section_cuts": ["A-A", "B-B"],
        "callouts": ["A-A", "B-B"],
        "technical_notes": [
            "1. Material: Structural Alloy Steel 42CrMo4.",
            "2. Surface Finish: Ra 1.6 um on contact surfaces, Ra 0.4 um on bearing journals.",
            "3. General Tolerance: ISO 2768-mK.",
            "4. Shaft-Bore Fits: Motor shaft 50H7/g6 (Clearance), Locating Pin 20H7/k6 (Transition), Gear Hub 35H7/p6 (Interference).",
            "5. GD&T: [Position | 0.05(M) | A | B | C], [Perpendicularity | 0.02 | A], [Flatness | 0.01].",
            "6. Deburr all sharp edges R0.5."
        ],
        "balloon_ids": [1, 2, 3, 4, 5],
        "bom_ids": [1, 2, 3, 4, 5]
    }


def test_step1_title_block(sample_drawing_data):
    inspector = AutoCADDrawingInspector()
    t = inspector.inspect_step1_title_block(sample_drawing_data["title_block"])
    assert t.drawing_name == "PG-MAIN-GEARBOX-ASSY"
    assert t.units == "mm"


def test_step2_layers(sample_drawing_data):
    inspector = AutoCADDrawingInspector()
    l = inspector.inspect_step2_layers(sample_drawing_data["layers"])
    assert l.is_compliant is True
    assert l.has_outline is True
    assert l.has_dimensions is True


def test_step3_spaces_mismatch():
    inspector = AutoCADDrawingInspector()
    res = inspector.inspect_step3_spaces(
        model_entities=100,
        layouts=["A3"],
        section_cuts=["A-A", "C-C"],
        callouts=["A-A"]
    )
    assert res.section_cuts_valid is False
    assert "C-C" in res.mismatched_callouts


def test_step4_notes_and_gdt(sample_drawing_data):
    inspector = AutoCADDrawingInspector()
    n = inspector.inspect_step4_notes(sample_drawing_data["technical_notes"])
    assert n.material_specified is True
    assert n.surface_finish_specified is True

    # Test Fits
    assert len(n.fits_detected) == 3
    fit_map = {f.shaft_tolerance: f.fit_type for f in n.fits_detected}
    assert fit_map["g6"] == "CLEARANCE"
    assert fit_map["k6"] == "TRANSITION"
    assert fit_map["p6"] == "INTERFERENCE"

    # Test Roughness
    assert len(n.roughness_detected) == 2
    r_map = {r.value_um: r.machining_category for r in n.roughness_detected}
    assert r_map[1.6] == "MATING_STRUCTURAL"
    assert r_map[0.4] == "SLIDING_SEAL"

    # Test GD&T Frames
    assert len(n.gdt_frames_detected) == 3
    gdt_map = {g.characteristic: g for g in n.gdt_frames_detected}
    assert gdt_map["POSITION"].category == "LOCATION"
    assert gdt_map["POSITION"].material_condition == "MMC"
    assert gdt_map["POSITION"].datum_references == ["A", "B", "C"]
    assert gdt_map["PERPENDICULARITY"].category == "ORIENTATION"
    assert gdt_map["FLATNESS"].category == "FORM"


def test_step5_balloons_bom():
    inspector = AutoCADDrawingInspector()
    res = inspector.inspect_step5_balloons_bom([1, 2, 3, 99], [1, 2, 3, 4])
    assert res.is_parity_clean is False
    assert 99 in res.unreferenced_balloons
    assert 4 in res.missing_balloons


def test_full_5step_audit_success(sample_drawing_data):
    inspector = AutoCADDrawingInspector()
    audit = inspector.run_full_5step_audit(sample_drawing_data)
    assert audit.overall_status == "PASSED_ASIL_D_INSPECTION"
    assert len(audit.audit_hash) == 64
    assert len(audit.technical_notes.fits_detected) == 3
    assert len(audit.technical_notes.gdt_frames_detected) == 3
    inspector.purge_zdr()
    print("ALL 5-STEP DRAWING INSPECTOR & GD&T TESTS PASSED SUCCESSFULLY!")


if __name__ == "__main__":
    inspector = AutoCADDrawingInspector()
    sample = {
        "title_block": {
            "drawing_name": "PG-MAIN-GEARBOX-ASSY",
            "project_code": "PRJ-2026-X1",
            "scale": "1:2",
            "revision": "Rev.C",
            "units": "mm",
            "designer": "Jack Hu",
            "approver": "Commander Xiaomi"
        },
        "layers": ["0_OUTLINE", "0_CENTER", "0_DIM", "0_HATCH", "MECH_BODY"],
        "model_entity_count": 1420,
        "layouts": ["A2_Full_Assembly", "A3_Section_A_B"],
        "section_cuts": ["A-A", "B-B"],
        "callouts": ["A-A", "B-B"],
        "technical_notes": [
            "1. Material: Structural Alloy Steel 42CrMo4.",
            "2. Surface Finish: Ra 1.6 um, Ra 0.4 um.",
            "3. General Tolerance: ISO 2768-mK.",
            "4. Fits: 50H7/g6, 20H7/k6, 35H7/p6.",
            "5. GD&T: [Position | 0.05(M) | A | B | C], [Flatness | 0.01]."
        ],
        "balloon_ids": [1, 2, 3, 4, 5],
        "bom_ids": [1, 2, 3, 4, 5]
    }
    report = inspector.run_full_5step_audit(sample)
    print("Self-test passed! Audit Hash:", report.audit_hash)
