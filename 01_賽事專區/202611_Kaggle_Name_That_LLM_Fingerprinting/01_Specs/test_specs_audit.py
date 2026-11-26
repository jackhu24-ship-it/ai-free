#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Drawer 01 Specs Audit Test (Rule 57/58/65)
Asserts the presence and non-emptiness of 4 diagrams, 1 table, and the specification markdown.
"""
import os
import unittest

class TestSpecsAudit(unittest.TestCase):
    def setUp(self):
        self.specs_dir = os.path.dirname(os.path.abspath(__file__))
        self.required_files = [
            "SPEC_01_Architecture_and_Mathematical_Model.md",
            "01_system_topology.mmd",
            "02_sequence_flow.mmd",
            "03_state_machine.mmd",
            "04_security_boundary.mmd",
            "table1_resource_defense_matrix.csv"
        ]

    def test_all_specs_artifacts_exist(self):
        for fname in self.required_files:
            fpath = os.path.join(self.specs_dir, fname)
            self.assertTrue(os.path.exists(fpath), f"Missing required specification artifact: {fname}")
            self.assertGreater(os.path.getsize(fpath), 10, f"Specification artifact is empty or truncated: {fname}")

    def test_diagrams_are_pure_mermaid(self):
        mmd_files = [f for f in self.required_files if f.endswith(".mmd")]
        for fname in mmd_files:
            fpath = os.path.join(self.specs_dir, fname)
            with open(fpath, "r", encoding="utf-8") as f:
                content = f.read().strip()
            self.assertFalse(content.startswith("```"), f"Diagram {fname} should be pure Mermaid without markdown fences")

    def test_resource_matrix_csv_headers(self):
        csv_path = os.path.join(self.specs_dir, "table1_resource_defense_matrix.csv")
        with open(csv_path, "r", encoding="utf-8") as f:
            header = f.readline().strip()
        expected_cols = ["metric_id", "specification", "target_limit", "defense_level", "breaker_action"]
        for col in expected_cols:
            self.assertIn(col, header, f"Missing column {col} in resource defense matrix CSV")

if __name__ == "__main__":
    unittest.main()
