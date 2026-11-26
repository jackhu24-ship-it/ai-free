# -*- coding: utf-8 -*-
"""
Four-Gate Atomic Closure Tests for MOD_75_LINT_AND_SCHEMA_AUDITOR.
"""
import sys
import os
import tempfile
import pytest
from pathlib import Path

MODULE_ROOT = Path(__file__).resolve().parent.parent
# Evict any collided 'src' in sys.modules
for mod in list(sys.modules.keys()):
    if mod == "src" or mod.startswith("src."):
        del sys.modules[mod]
if str(MODULE_ROOT) not in sys.path:
    sys.path.insert(0, str(MODULE_ROOT))

from src.runner import SchemaAuditorRunner


def test_gate1_nominal_and_ghost_rejection():
    """Gate 1: Verifies nominal spec passes and empty/short zombie file triggers E-STOP."""
    runner = SchemaAuditorRunner("TEST_GATE_1")
    runner._phase1_ingress(str(MODULE_ROOT))
    runner._phase2_staging({
        "spec_rel_path": "docs/SPEC_75_LINT_SCHEMA_AUDITOR.md",
        "code_rel_path": "src/runner.py",
        "min_chars": 300,
    })
    ok, msg = runner._phase3_compute()
    assert ok is True

    # Test Ghost File (<50 chars) rejection
    with tempfile.TemporaryDirectory() as tmpdir:
        ghost_file = Path(tmpdir) / "docs" / "SPEC_GHOST.md"
        ghost_file.parent.mkdir(parents=True, exist_ok=True)
        ghost_file.write_text("# Ghost Spec\nShort content", encoding="utf-8")

        bad_runner = SchemaAuditorRunner("TEST_GHOST_FAIL")
        bad_runner._phase1_ingress(tmpdir)
        bad_runner._phase2_staging({"spec_rel_path": "docs/SPEC_GHOST.md", "min_chars": 500})
        with pytest.raises(ValueError, match="無效殭屍檔"):
            bad_runner._phase3_compute()


def test_gate2_syntax_and_table_pipe_check():
    """Gate 2: Verifies broken markdown table or missing block triggers SyntaxError."""
    with tempfile.TemporaryDirectory() as tmpdir:
        broken_doc = Path(tmpdir) / "docs" / "SPEC_BROKEN.md"
        broken_doc.parent.mkdir(parents=True, exist_ok=True)
        # Contains 'graph' to pass block check, but broken table on purpose
        content = "# Broken Table Spec\ngraph TD\n" + "A" * 400 + "\n| col1\n"
        broken_doc.write_text(content, encoding="utf-8")

        runner = SchemaAuditorRunner("TEST_GATE_2")
        runner._phase1_ingress(tmpdir)
        runner._phase2_staging({"spec_rel_path": "docs/SPEC_BROKEN.md", "min_chars": 300})
        with pytest.raises(SyntaxError, match="表格排版破損"):
            runner._phase3_compute()


def test_gate3_dangling_pointer_trap():
    """Gate 3: Verifies dangling code pointer in markdown triggers FileNotFoundError."""
    with tempfile.TemporaryDirectory() as tmpdir:
        dangling_doc = Path(tmpdir) / "docs" / "SPEC_DANGLING.md"
        dangling_doc.parent.mkdir(parents=True, exist_ok=True)
        content = "# Dangling Doc\ngraph TD\n| a | b | c |\n" + "B" * 400 + "\nSee `src/phantom_nonexistent.py` for details.\n"
        dangling_doc.write_text(content, encoding="utf-8")

        runner = SchemaAuditorRunner("TEST_GATE_3")
        runner._phase1_ingress(tmpdir)
        runner._phase2_staging({"spec_rel_path": "docs/SPEC_DANGLING.md", "min_chars": 300})
        with pytest.raises(FileNotFoundError, match="懸空指針"):
            runner._phase3_compute()


def test_gate4_code_doc_parity_and_zdr():
    """Gate 4: Verifies Python AST method parity and 2-Pass ZDR memory zeroing."""
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create valid doc
        valid_doc = Path(tmpdir) / "docs" / "SPEC_VALID.md"
        valid_doc.parent.mkdir(parents=True, exist_ok=True)
        valid_doc.write_text("# Valid\ngraph TD\n" + "C" * 400 + "\n| a | b | c |\n", encoding="utf-8")

        # Create python code missing '_phase4_governance'
        bad_code = Path(tmpdir) / "src" / "bad_runner.py"
        bad_code.parent.mkdir(parents=True, exist_ok=True)
        bad_code.write_text("def _phase1_ingress(): pass\ndef _phase2_staging(): pass\n", encoding="utf-8")

        runner = SchemaAuditorRunner("TEST_GATE_4")
        runner._phase1_ingress(tmpdir)
        runner._phase2_staging({
            "spec_rel_path": "docs/SPEC_VALID.md",
            "code_rel_path": "src/bad_runner.py",
            "min_chars": 300,
            "required_methods": ["_phase1_ingress", "_phase4_governance"],
        })
        with pytest.raises(AttributeError, match="_phase4_governance"):
            runner._phase3_compute()

    # Nominal ZDR & WORM check on self
    nominal_runner = SchemaAuditorRunner("TEST_NOMINAL_ZDR")
    nominal_runner._phase1_ingress(str(MODULE_ROOT))
    nominal_runner._phase2_staging({
        "spec_rel_path": "docs/SPEC_75_LINT_SCHEMA_AUDITOR.md",
        "code_rel_path": "src/runner.py",
        "min_chars": 300,
    })
    nominal_runner._phase3_compute()
    receipt = nominal_runner._phase4_governance()
    assert receipt["status"] == "PRODUCTION_READY"
    assert receipt["zdr_residual_mb"] == 0.0
    assert receipt["receipt_id"].startswith("PG-RECEIPT-LINT-")
