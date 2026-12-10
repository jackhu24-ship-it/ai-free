"""
Unit Closure & ASIL-D Defense Verification for PG-MOD-SW-AUTO
Tests parametric parsing, geometry bounds checking, VBA compilation, and WORM receipts.
"""
import pytest
import os
import json
import tempfile
from ..src.engine.solidworks_batch_engine import SolidWorksBatchEngine


@pytest.fixture
def sample_spec():
    return {
        "batch_id": "TEST_BATCH_SW_001",
        "units": "meters",
        "components": [
            {
                "part_name": "Bracket_Test_01",
                "length": 0.12,
                "width": 0.08,
                "thickness": 0.015,
                "hole_diameter": 0.01,
                "fillet_radius": 0.005
            },
            {
                "part_name": "Flange_Test_02",
                "length": 0.15,
                "width": 0.15,
                "thickness": 0.020,
                "hole_diameter": 0.012,
                "fillet_radius": 0.008
            }
        ]
    }


def test_geometric_boundary_validation():
    engine = SolidWorksBatchEngine()
    
    # Valid
    valid_comp = {
        "part_name": "OK_Part",
        "length": 0.1, "width": 0.1, "thickness": 0.02,
        "hole_diameter": 0.01, "fillet_radius": 0.005
    }
    is_ok, errs = engine.validate_component_spec(valid_comp)
    assert is_ok is True
    assert len(errs) == 0

    # Invalid: Hole exceeds minimum span
    bad_hole = {
        "part_name": "Bad_Hole",
        "length": 0.05, "width": 0.04, "thickness": 0.02,
        "hole_diameter": 0.05, "fillet_radius": 0.002
    }
    is_ok, errs = engine.validate_component_spec(bad_hole)
    assert is_ok is False
    assert any("exceeds minimum part span" in e for e in errs)

    # Invalid: Fillet radius >= thickness
    bad_fillet = {
        "part_name": "Bad_Fillet",
        "length": 0.1, "width": 0.1, "thickness": 0.01,
        "hole_diameter": 0.01, "fillet_radius": 0.015
    }
    is_ok, errs = engine.validate_component_spec(bad_fillet)
    assert is_ok is False
    assert any("strictly less than thickness" in e for e in errs)


def test_vba_macro_generation(sample_spec):
    with tempfile.TemporaryDirectory() as tmp_dir:
        engine = SolidWorksBatchEngine(output_dir=tmp_dir)
        vba = engine.generate_vba_macro(sample_spec["components"])
        
        # Verify §3.4.35 Pure ASCII
        assert all(ord(c) < 128 for c in vba)
        
        # Verify Core Machining APIs
        assert "FeatureExtrusion3" in vba
        assert "FeatureCut4" in vba
        assert "FeatureFillet" in vba
        assert "Bracket_Test_01" in vba
        assert "Flange_Test_02" in vba


def test_full_batch_pipeline_execution(sample_spec):
    with tempfile.TemporaryDirectory() as tmp_dir:
        engine = SolidWorksBatchEngine(output_dir=tmp_dir)
        json_path = os.path.join(tmp_dir, "test_spec.json")
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(sample_spec, f)

        res = engine.process_batch(json_path)
        assert res["batch_id"] == "TEST_BATCH_SW_001"
        assert res["processed_count"] == 2
        assert len(res["audit_worm_hash"]) == 64
        assert os.path.exists(res["vba_macro_path"])
        
        # Check mass computation
        bracket = res["components"][0]
        assert bracket["estimated_mass_kg"] > 0
        assert bracket["net_volume_m3"] > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
