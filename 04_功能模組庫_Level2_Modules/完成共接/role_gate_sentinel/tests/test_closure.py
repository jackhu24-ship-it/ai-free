# -*- coding: utf-8 -*-
"""Gate 1: Unit & Boundary Closure Test for PG-MOD-77."""

import sys
import os
import unittest
from pathlib import Path

# Add src to path
base_dir = Path(__file__).parent.parent
sys.path.insert(0, str(base_dir))

from src.tool_binding_matrix import ToolBindingMatrix
from src.ramdisk_sentinel import RAMDiskSentinel
from src.deterministic_gatekeeper import DeterministicGatekeeper

class TestPGMOD77Closure(unittest.TestCase):
    def setUp(self):
        self.matrix = ToolBindingMatrix()
        self.ramdisk = RAMDiskSentinel()
        self.gatekeeper = DeterministicGatekeeper(repo_path=str(base_dir.parent.parent.parent))

    def test_01_tool_schema_filtering(self):
        """Test API Schema physical stripping for Phase 1 (Architect)."""
        all_tools = [
            {"name": "read_file", "description": "Read file"},
            {"name": "write_doc", "description": "Write doc"},
            {"name": "write_code", "description": "Write code"},
            {"name": "git_commit", "description": "Commit git"},
            {"name": "exec_shell", "description": "Shell execution"}
        ]
        filtered = self.matrix.filter_tool_definitions("phase_1_spec_architect", all_tools)
        names = [t["name"] for t in filtered]
        self.assertIn("read_file", names)
        self.assertIn("write_doc", names)
        self.assertNotIn("write_code", names)
        self.assertNotIn("git_commit", names)
        self.assertNotIn("exec_shell", names)

    def test_02_invocation_interception(self):
        """Test physical invocation rejection for forbidden tools."""
        # Allowed
        self.assertTrue(self.matrix.intercept_invocation("phase_1_spec_architect", "read_file"))
        
        # Blocked: write_code in Phase 1
        with self.assertRaises(PermissionError):
            self.matrix.intercept_invocation("phase_1_spec_architect", "write_code")

        # Blocked: git_push in Phase 2
        with self.assertRaises(PermissionError):
            self.matrix.intercept_invocation("phase_2_core_implementer", "git_push")

        # Path-level block: Phase 1 trying to write code outside docs/
        with self.assertRaises(PermissionError):
            self.matrix.intercept_invocation(
                "phase_1_spec_architect",
                "write_doc",
                {"path": "src/bad_kernel.py"}
            )

    def test_03_ramdisk_sensing_and_zdr(self):
        """Test RAM Disk mounting, isolated temp write, and 3-Pass ZDR shredding."""
        sandbox = self.ramdisk.mount_sandbox()
        self.assertTrue(sandbox.exists())

        # Write dummy sensitive artifact
        test_file = sandbox / "sensitive_audit.log"
        with open(test_file, "wb") as f:
            f.write(b"TOP_SECRET_PHANTOM_KEY_1234567890" * 100)
        self.assertTrue(test_file.exists())

        # Shred and verify 0.00 MB
        residue = self.ramdisk.shred_and_clean_zdr()
        self.assertEqual(residue, 0.00)
        self.assertFalse(test_file.exists())

    def test_04_sha256_tree_immutability(self):
        """Test deterministic hash tree calculation."""
        tree = self.gatekeeper.compute_sha256_tree(base_dir / "src")
        self.assertIn("ramdisk_sentinel.py", tree)
        self.assertIn("tool_binding_matrix.py", tree)
        self.assertIn("deterministic_gatekeeper.py", tree)
        # Verify hash length
        for fname, h in tree.items():
            self.assertEqual(len(h), 64)

if __name__ == "__main__":
    unittest.main()
