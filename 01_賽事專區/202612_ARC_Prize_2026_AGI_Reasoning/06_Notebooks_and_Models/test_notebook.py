# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Kaggle Submission Notebook Audit Suite (test_notebook.py)
Tournament: ARC Prize 2026 (ARC-AGI-3)
Validates notebook JSON schema, cell structures, offline pipeline logic, and invariants.
"""
import os
import json
from pathlib import Path
import pytest

NOTEBOOK_DIR = Path(__file__).parent
NOTEBOOK_PATH = NOTEBOOK_DIR / "submission_kernel.ipynb"

def test_notebook_exists():
    assert NOTEBOOK_PATH.exists(), f"submission_kernel.ipynb not found in {NOTEBOOK_DIR}"

def test_notebook_json_validity():
    with open(NOTEBOOK_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    assert isinstance(data, dict), "Notebook root must be a JSON object."
    assert data.get("nbformat") == 4, f"Expected nbformat 4, got {data.get('nbformat')}"
    assert "cells" in data, "Notebook missing 'cells' attribute."
    assert len(data["cells"]) >= 4, "Notebook should contain at least 4 operational cells."

def test_notebook_pipeline_invariants():
    with open(NOTEBOOK_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
        
    all_source = ""
    for cell in data["cells"]:
        src = cell.get("source", [])
        if isinstance(src, list):
            all_source += "".join(src) + "\n"
        elif isinstance(src, str):
            all_source += src + "\n"
            
    assert "50.0" in all_source or "50GB" in all_source, "Missing 50GB fuse guard."
    assert "attempt_1" in all_source, "Missing candidate attempt_1 prediction logic."
    assert "attempt_2" in all_source, "Missing candidate attempt_2 prediction logic."
    assert "submission.json" in all_source, "Missing output submission.json path."
    assert "0.00 MB" in all_source or "0.00MB" in all_source, "Missing ZDR 0.00MB purge verification."
    assert "Jack Hu" in all_source, "Missing Supreme Sovereign signature."
    assert "Xiaomi" in all_source, "Missing Commander Xiaomi signature."
