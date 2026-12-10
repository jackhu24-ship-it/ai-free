# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Drawer 06 Notebooks Audit Suite
Validates Jupyter notebook JSON integrity, syntax correctness, and ZDR guards.
"""
import os
import json
import unittest

class TestNotebookAudit(unittest.TestCase):
    def setUp(self):
        self.nb_dir = os.path.dirname(os.path.abspath(__file__))
        self.nb_path = os.path.join(self.nb_dir, "submission_kernel.ipynb")

    def test_notebook_exists_and_valid_json(self):
        self.assertTrue(os.path.exists(self.nb_path), "submission_kernel.ipynb does not exist")
        with open(self.nb_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.assertIn("cells", data)
        self.assertIn("nbformat", data)
        self.assertGreaterEqual(data["nbformat"], 4)

    def test_notebook_code_cells_syntax(self):
        with open(self.nb_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        code_cells = [c for c in data["cells"] if c.get("cell_type") == "code"]
        self.assertGreaterEqual(len(code_cells), 3, "Notebook must contain at least 3 code cells")

        full_code = ""
        for cell in code_cells:
            src = "".join(cell.get("source", []))
            full_code += src + "\n"

        # Check Python syntax validity
        compiled_code = compile(full_code, "submission_kernel.ipynb", "exec")
        self.assertIsNotNone(compiled_code)

        # Check for 50GB fuse guard and ZDR 0.00MB purge
        self.assertIn("50.0", full_code, "50GB VRAM guard not declared in notebook")
        self.assertIn("residual_mb == 0.00", full_code, "ZDR 0.00 MB residual assertion missing")

if __name__ == "__main__":
    unittest.main()
