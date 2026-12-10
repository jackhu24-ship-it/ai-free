#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Drawer 06 Notebook Audit Test
Asserts valid JSON format Jupyter Notebook, nbformat 4, presence of execution pipeline, and ZDR zeroing.
"""
import os
import json
import unittest

class TestNotebookAudit(unittest.TestCase):
    def setUp(self):
        self.nb_path = os.path.join(os.path.dirname(__file__), "submission_kernel.ipynb")

    def test_notebook_file_exists(self):
        self.assertTrue(os.path.exists(self.nb_path), "submission_kernel.ipynb must exist")

    def test_notebook_json_validity(self):
        with open(self.nb_path, "r", encoding="utf-8") as f:
            nb = json.load(f)

        self.assertIn("cells", nb)
        self.assertIn("metadata", nb)
        self.assertEqual(nb.get("nbformat"), 4)
        self.assertGreaterEqual(len(nb["cells"]), 3)

    def test_pipeline_logic_present(self):
        with open(self.nb_path, "r", encoding="utf-8") as f:
            content = f.read()

        self.assertIn("GemmaCodingAgentCore", content)
        self.assertIn("generate_patch", content)
        self.assertIn("MAX_VRAM_GB = 50.0", content)
        self.assertIn("submission.json", content)
        self.assertIn("0.00 MB", content)

if __name__ == "__main__":
    unittest.main()
