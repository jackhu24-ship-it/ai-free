"""
Unit Closure & ASIL-D Defense Verification for MOD_SOLIDWORKS_EXPORT_ENGINE
Tests STEP generation, binary GLB container compliance, VBA macro export, and WORM receipts.
"""
import pytest
import os
import tempfile
import struct
from ..scripts.export_step_glb import SolidWorksExportEngine


def test_synthetic_step_generation():
    with tempfile.TemporaryDirectory() as tmp_dir:
        engine = SolidWorksExportEngine(require_live=False)
        step_path = os.path.join(tmp_dir, "test_part.step")
        engine.generate_synthetic_step("test_part", step_path)

        assert os.path.exists(step_path)
        content = open(step_path, "r", encoding="utf-8").read()
        assert "ISO-10303-21;" in content
        assert "HEADER;" in content
        assert "END-ISO-10303-21;" in content


def test_synthetic_glb_binary_compliance():
    with tempfile.TemporaryDirectory() as tmp_dir:
        engine = SolidWorksExportEngine(require_live=False)
        glb_path = os.path.join(tmp_dir, "test_part.glb")
        engine.generate_synthetic_glb("test_part", glb_path)

        assert os.path.exists(glb_path)
        with open(glb_path, "rb") as f:
            magic, version, length = struct.unpack('<4sII', f.read(12))
            assert magic == b'glTF'
            assert version == 2
            assert length > 12


def test_vba_macro_generation():
    with tempfile.TemporaryDirectory() as tmp_dir:
        engine = SolidWorksExportEngine(require_live=False)
        macro = engine.generate_export_vba_macro("Chassis_Arm", tmp_dir)
        
        # Verify §3.4.35 Pure ASCII
        assert all(ord(c) < 128 for c in macro)
        assert "SaveAs" in macro
        assert "Chassis_Arm.step" in macro
        assert "Chassis_Arm.glb" in macro


def test_full_export_pipeline_receipt():
    with tempfile.TemporaryDirectory() as tmp_dir:
        engine = SolidWorksExportEngine(require_live=False)
        receipt = engine.export_active_model(tmp_dir, default_name="Autonomous_Drone_Hub")

        assert receipt["model_title"] == "Autonomous_Drone_Hub"
        assert receipt["status"] == "HEADLESS_DETERMINISTIC_EXPORT_SUCCESS"
        assert os.path.exists(receipt["artifacts"]["step_path"])
        assert os.path.exists(receipt["artifacts"]["glb_path"])
        assert len(receipt["artifacts"]["step_sha256"]) == 64
        assert len(receipt["artifacts"]["glb_sha256"]) == 64
        assert len(receipt["audit_hash"]) == 64


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
