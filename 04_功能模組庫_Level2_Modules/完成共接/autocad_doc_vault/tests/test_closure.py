"""Gate 1 Atomic Closure Tests for PG-MOD-36-AUTOCAD-DOC-VAULT."""
import os
import sqlite3
import stat
import tempfile
import unittest
from pathlib import Path

import ezdxf
from openpyxl import load_workbook

from src.kernels.integrity_gate_kernel import (
    IntegrityGateError,
    count_collisions,
    detect_and_damp_label_collisions,
)
from src.runner import AutoCADDocVaultRunner


def make_sample_dxf(path: Path) -> Path:
    doc = ezdxf.new("R2010")
    doc.layers.add("HARNESS", color=1)
    doc.layers.add("CONNECTORS", color=5)
    blk = doc.blocks.new(name="CONN_23P")
    blk.add_lwpolyline([(-5, -5), (5, -5), (5, 5), (-5, 5), (-5, -5)])
    blk.add_attdef("PART_NO", insert=(0, 6))
    blk2 = doc.blocks.new(name="CUSTOM_BRACKET")
    blk2.add_circle((0, 0), 4)

    msp = doc.modelspace()
    i1 = msp.add_blockref("CONN_23P", (50, 50), dxfattribs={"layer": "CONNECTORS"})
    i1.add_auto_attribs({"PART_NO": "TE-AMPSEAL-23P"})
    i2 = msp.add_blockref("CONN_23P", (150, 50), dxfattribs={"layer": "CONNECTORS"})
    i2.add_auto_attribs({"PART_NO": "TE-AMPSEAL-23P"})
    msp.add_blockref("CUSTOM_BRACKET", (100, 100), dxfattribs={"layer": "CONNECTORS"})
    msp.add_line((50, 50), (150, 50), dxfattribs={"layer": "HARNESS"})
    doc.saveas(str(path))
    return path


class TestAutoCADDocVaultClosure(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="cad_vault_test_"))
        self.raw_dxf = make_sample_dxf(self.tmp / "sample_harness.dxf")
        self.schema_path = self.tmp / "schema.json"
        self.schema_path.write_text('{"known_blocks": ["CONN_23P"]}', encoding="utf-8")

    def test1_readonly_freeze_and_ezdxf_extraction(self):
        runner = AutoCADDocVaultRunner(
            vault_root=self.tmp / "vault",
            scratch_dir=self.tmp / "scratch",
            audit_dir=self.tmp / "audit",
            schema_mapping_path=self.schema_path,
        )
        spec = {
            "title_block": {"project_code": "911976", "drawing_no": "DWG-001", "author": "JackHu"},
            "parts": [
                {"block": "CONN_23P", "part_no": "TE-AMPSEAL-23P", "x": 50, "y": 50},
                {"block": "CONN_23P", "part_no": "TE-AMPSEAL-23P", "x": 150, "y": 50},
            ],
        }
        res = runner.run_pipeline([self.raw_dxf], spec, self.tmp / "out")

        # Read-only snapshot verified
        snap = Path(res["frozen"][0]["snapshot"])
        self.assertTrue(snap.exists())
        self.assertFalse(bool(snap.stat().st_mode & stat.S_IWRITE))

        # Extraction verified (known + unclassified + wire length)
        ext = res["extracted"][0]
        self.assertEqual(ext["bom_counts"]["CONN_23P"], 2)
        self.assertEqual(ext["unclassified_blocks"], ["CUSTOM_BRACKET"])
        self.assertAlmostEqual(ext["wire_lengths_by_layer"]["HARNESS"], 100.0)

        # SQLite WAL persistence verified
        with sqlite3.connect(str(self.tmp / "vault" / "vault_params.db")) as conn:
            row = conn.execute("SELECT block_count FROM extracted_drawings WHERE source_file='sample_harness.dxf'").fetchone()
            self.assertEqual(row[0], 3)

        # BOM xlsx quantity 100% matches DXF parts
        wb = load_workbook(res["deliverables"]["bom_xlsx"])
        ws = wb["BOM"]
        self.assertEqual(ws["A3"].value, "CONN_23P")
        self.assertEqual(ws["C3"].value, 2)

        # 2-Pass ZDR zero residual
        self.assertEqual(res["zdr"]["status"], "ZDR_VERIFIED")
        self.assertEqual(res["zdr"]["residual_bytes"], 0)
        self.assertFalse((self.tmp / "scratch").exists())

    def test2_135x_collision_damping(self):
        overlapping = [
            {"block": "A", "x": 100.0, "y": 100.0},
            {"block": "B", "x": 102.0, "y": 100.0},
            {"block": "C", "x": 104.0, "y": 100.0},
        ]
        resolved, moves = detect_and_damp_label_collisions(overlapping, min_gap=20.0, damping=1.35)
        self.assertGreater(moves, 0)
        self.assertEqual(count_collisions(resolved, min_gap=20.0), 0)

    def test3_missing_field_trips_and_still_runs_zdr(self):
        runner = AutoCADDocVaultRunner(
            vault_root=self.tmp / "vault2",
            scratch_dir=self.tmp / "scratch2",
            audit_dir=self.tmp / "audit2",
        )
        bad_spec = {"title_block": {"project_code": "911976"}, "parts": [{"block": "A", "x": 10, "y": 10}]}
        with self.assertRaises(IntegrityGateError):
            runner.run_pipeline([self.raw_dxf], bad_spec, self.tmp / "out2")
        self.assertFalse((self.tmp / "scratch2").exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
