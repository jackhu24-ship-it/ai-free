# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Drawer 01 Specs Audit Suite
Validates the presence, purity, and integrity of the 4 diagrams and 1 table.
"""
import os
import csv
import unittest

class TestSpecsAudit(unittest.TestCase):
 def setUp(self):
 self.specs_dir = os.path.dirname(os.path.abspath(__file__))

 def test_diagrams_exist_and_pure(self):
 diagram_files = [
 "01_system_topology.mmd",
 "02_sequence_flow.mmd",
 "03_state_machine.mmd",
 "04_security_boundary.mmd"
 ]
 for diag in diagram_files:
 path = os.path.join(self.specs_dir, diag)
 self.assertTrue(os.path.exists(path), f"Missing diagram: {diag}")
 with open(path, "r", encoding="utf-8") as f:
 content = f.read().strip()
 self.assertGreater(len(content), 20, f"Diagram {diag} is too short or empty")
 # Rule 57/58: pure mermaid diagrams must not contain markdown code fences
 self.assertNotIn("```", content, f"Diagram {diag} contains markdown code fence")

 def test_table1_csv_integrity(self):
 csv_path = os.path.join(self.specs_dir, "table1_resource_defense_matrix.csv")
 self.assertTrue(os.path.exists(csv_path), "table1_resource_defense_matrix.csv missing")
 with open(csv_path, "r", encoding="utf-8") as f:
 reader = csv.DictReader(f)
 rows = list(reader)
 self.assertGreaterEqual(len(rows), 5, "Table 1 must have at least 5 defense rows")
 expected_cols = {"Indicator_Code", "Specification_Item", "Target_Limit", "Defense_Level", "Breach_Action"}
 self.assertTrue(expected_cols.issubset(set(reader.fieldnames)), "CSV columns mismatch")

 def test_markdown_specs_exist(self):
 spec_md = os.path.join(self.specs_dir, "SPEC_01_Architecture_and_Mathematical_Model.md")
 rules_md = os.path.join(self.specs_dir, "01_Official_Rules_and_Requirements.md")
 self.assertTrue(os.path.exists(spec_md), "SPEC_01 markdown missing")
 self.assertTrue(os.path.exists(rules_md), "Rules markdown missing")
 with open(spec_md, "r", encoding="utf-8") as f:
 content = f.read()
 self.assertIn("```mermaid", content)
 self.assertIn(" ： Defense MetricsMatrix", content)

if __name__ == "__main__":
 unittest.main()
