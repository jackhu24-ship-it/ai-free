r"""
PG-MOD-FACTORY :: Unit Test Closure Gate
Tests the four phases of the sovereign fabricator:
  1. Sandbox Provisioning & Isolation
  2. Three-Act Synthesis & Spec-First Verification
  3. Preflight Zero-Byte & Mandatory Drawers Assertion
  4. Atomic Truth Transfer & WORM Receipt Generation
"""

import os
import sys
import tempfile
import unittest
from pathlib import Path

# Setup import path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from src.kernels.sandbox_isolator import SandboxIsolator
from src.kernels.truth_transfer_kernel import TruthTransferKernel
from src.engine.three_act_synthesizer import ThreeActSynthesizer


class TestPGModFactoryClosure(unittest.TestCase):
    """Test suite for PG-MOD-FACTORY closure assertions."""

    def setUp(self):
        self.test_dir = tempfile.TemporaryDirectory()
        self.temp_root = Path(self.test_dir.name)
        self.module_folder = "test_mod_sovereign"

    def tearDown(self):
        self.test_dir.cleanup()

    def test_01_sandbox_isolator_provision(self):
        """Tests sandbox provision and status metrics."""
        isolator = SandboxIsolator(self.module_folder, sandbox_root=self.temp_root)
        sb_path = isolator.provision()
        self.assertTrue(sb_path.exists())
        self.assertTrue(sb_path.is_dir())

        status = isolator.get_status()
        self.assertTrue(status["exists"])
        self.assertEqual(status["file_count"], 0)

    def test_02_three_act_synthesis(self):
        """Tests standard three-act scaffolding and spec generation."""
        isolator = SandboxIsolator(self.module_folder, sandbox_root=self.temp_root)
        sb_path = isolator.provision()

        synth = ThreeActSynthesizer(
            sb_path,
            module_designation="PG-MOD-TEST",
            module_name_zh="測試模組",
            module_name_en="Test Sovereign Module"
        )
        drawers = synth.act_1_scaffold()
        self.assertGreater(len(drawers), 0)
        self.assertTrue((sb_path / "docs").exists())
        self.assertTrue((sb_path / "diagrams").exists())

        specs = synth.act_2_spec_first()
        self.assertTrue(Path(specs["spec"]).exists())
        self.assertTrue(Path(specs["matrix"]).exists())

    def test_03_truth_transfer_preflight_and_atomic_execution(self):
        """Tests preflight checks and atomic WORM synchronization."""
        sb_path = self.temp_root / "sandbox" / self.module_folder
        target_path = self.temp_root / "target" / self.module_folder

        synth = ThreeActSynthesizer(
            sb_path,
            module_designation="PG-MOD-TEST",
            module_name_zh="測試模組",
            module_name_en="Test Sovereign Module"
        )
        synth.act_1_scaffold()
        synth.act_2_spec_first()

        # Add a dummy implementation file
        src_file = sb_path / "src" / "sample.py"
        src_file.write_text("# implementation code\n", encoding="utf-8")

        transfer = TruthTransferKernel(sb_path, target_path)
        compliant, errors = transfer.audit_preflight()
        self.assertTrue(compliant, f"Preflight errors: {errors}")

        receipt = transfer.execute_atomic_transfer()
        self.assertEqual(receipt["compliance_status"], "PASS")
        self.assertEqual(receipt["seal"], "PG-WORM-SEAL-VERIFIED")
        self.assertTrue((target_path / "docs").exists())
        self.assertTrue((target_path / "src" / "sample.py").exists())

    def test_04_tournament_mode_synthesis_and_transfer(self):
        """Tests official 10-drawer tournament scaffolding and atomic transfer."""
        sb_path = self.temp_root / "sandbox" / "202611_Test_Tournament"
        target_path = self.temp_root / "target" / "202611_Test_Tournament"

        synth = ThreeActSynthesizer(
            sb_path,
            module_designation="202611_Test_Tournament",
            module_name_zh="測試大賽專案",
            module_name_en="Test Hackathon Challenge",
            mode="tournament"
        )
        drawers = synth.act_1_scaffold()
        self.assertEqual(len(drawers), 10)
        self.assertTrue((sb_path / "01_Specs").exists())
        self.assertTrue((sb_path / "05_DemoVideo_1440P").exists())
        self.assertTrue((sb_path / "match_manifest.yaml").exists())

        synth.act_2_spec_first()
        (sb_path / "03_Code" / "main.py").write_text("# tournament code\n", encoding="utf-8")
        (sb_path / "07_Submission" / "pitch.txt").write_text("Short Pitch: Test Challenge\n", encoding="utf-8")

        transfer = TruthTransferKernel(sb_path, target_path, mode="tournament")
        compliant, errors = transfer.audit_preflight()
        self.assertTrue(compliant, f"Preflight errors: {errors}")

        receipt = transfer.execute_atomic_transfer()
        self.assertEqual(receipt["compliance_status"], "PASS")
        self.assertEqual(receipt["mode"], "tournament")
        self.assertTrue((target_path / "01_Specs").exists())
        self.assertTrue((target_path / "08_AuditReceipts").exists())


if __name__ == "__main__":
    unittest.main()
