# -*- coding: utf-8 -*-
"""PHANToM Grid - AutoCAD Component Engine Closure Tests.

Module ID: MOD_AUTOCAD_COMPONENT_ENGINE
"""

import json
import os
import sys

MODULE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SRC_DIR = os.path.join(MODULE_ROOT, "src")
ENGINE_DIR = os.path.join(SRC_DIR, "engine")
for p in [MODULE_ROOT, SRC_DIR, ENGINE_DIR]:
    if p not in sys.path:
        sys.path.insert(0, p)

from autocad_engine import AutoCADComponentEngine  # noqa: E402
from run_engine import main  # noqa: E402


def test_block_definition_and_staging():
    engine = AutoCADComponentEngine(MODULE_ROOT)
    engine.define_block("TEST_BLOCK", [{"type": "LINE", "start": "0,0", "end": "5,5"}])

    assert "TEST_BLOCK" in engine.blocks
    assert engine.blocks["TEST_BLOCK"]["status"] == "staged"
    assert engine.blocks["TEST_BLOCK"]["damping_factor"] == 1.35


def test_lisp_and_bom_extraction(tmp_path):
    engine = AutoCADComponentEngine(str(tmp_path))
    engine.define_block(
        "HARNESS_PLUG",
        [
            {"type": "CIRCLE", "center": "0,0", "radius": "3.5"},
            {"type": "LINE", "start": "0,0", "end": "10,0"},
        ],
    )

    lisp_file = str(tmp_path / "batch.lsp")
    bom_file = str(tmp_path / "bom.json")

    engine.generate_lisp_script(lisp_file)
    engine.extract_bom(bom_file)

    assert os.path.exists(lisp_file)
    with open(lisp_file, "r", encoding="utf-8") as f:
        lisp_content = f.read()
    assert "c:PHANTOM_BATCH_EXEC" in lisp_content
    assert "HARNESS_PLUG" in lisp_content

    assert os.path.exists(bom_file)
    with open(bom_file, "r", encoding="utf-8") as f:
        bom_data = json.load(f)
    assert bom_data["module"] == "MOD_AUTOCAD_COMPONENT_ENGINE"
    assert bom_data["total_blocks"] == 1
    assert "HARNESS_PLUG" in bom_data["blocks"]


def test_run_engine_integration():
    main()
    lisp_out = os.path.join(MODULE_ROOT, "src", "kernels", "batch_compile.lsp")
    bom_out = os.path.join(MODULE_ROOT, "assets", "audit_receipts", "bom_report.json")

    assert os.path.exists(lisp_out)
    assert os.path.exists(bom_out)
