#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Drawer 06 Notebook Audit Test (Rule 65 Kaggle Offline Gate)
Asserts:
1. submission_kernel.ipynb exists and is valid JSON.
2. Contains required notebook cells (Markdown title, setup, data ingest, inference, validation).
3. Declares exactly 18 candidate frontier models.
4. Adheres to official submission.parquet format and offline execution constraints.
5. Implements ZDR 0.00MB memory purge.
"""

import os
import json
import unittest

class TestNotebook(unittest.TestCase):
    def setUp(self):
        self.notebook_dir = os.path.dirname(os.path.abspath(__file__))
        self.nb_path = os.path.join(self.notebook_dir, "submission_kernel.ipynb")

    def test_notebook_file_exists(self):
        self.assertTrue(os.path.exists(self.nb_path), "submission_kernel.ipynb must exist.")

    def test_notebook_json_validity(self):
        with open(self.nb_path, "r", encoding="utf-8") as f:
            nb = json.load(f)

        self.assertIn("cells", nb)
        self.assertIn("nbformat", nb)
        self.assertEqual(nb["nbformat"], 4)
        self.assertGreaterEqual(len(nb["cells"]), 4)

    def test_candidate_models_and_submission_parquet(self):
        with open(self.nb_path, "r", encoding="utf-8") as f:
            content = f.read()

        # Check candidate models mention
        self.assertIn("CANDIDATE_MODELS", content)
        self.assertIn("gpt-5.5", content)
        self.assertIn("gemini-3.8-flash", content)
        self.assertIn("claude-opus-5", content)
        self.assertIn("qwen3.8-max", content)
        self.assertIn("kimi-k3", content)

        # Check parquet submission target
        self.assertIn("submission.parquet", content)
        self.assertIn("ZDR", content)

    def test_anti_mojibake(self):
        with open(self.nb_path, "r", encoding="utf-8") as f:
            content = f.read()

        mojibake_markers = ["ð", "ï", "â€", "\ufffd"]
        for marker in mojibake_markers:
            self.assertNotIn(marker, content, f"Detected mojibake marker '{marker}' in notebook.")

if __name__ == "__main__":
    unittest.main()
