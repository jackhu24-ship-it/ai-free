"""Track B2: Database-Driven AutoCAD (.dxf), Excel BOM (.xlsx), and Print-Ready HTML Report Synthesizer."""
from __future__ import annotations
import os
from pathlib import Path
from typing import Any, Dict, List

import ezdxf
from openpyxl import Workbook

from src.kernels.integrity_gate_kernel import (
    DAMPING_FACTOR,
    count_collisions,
    detect_and_damp_label_collisions,
    validate_required_fields,
)


class DocSynthesizer:
    REQUIRED_TITLE_FIELDS = ["project_code", "drawing_no", "author"]

    def __init__(self, vault_root: Path | str):
        self.vault_root = Path(vault_root)

    def synthesize_package(
        self,
        spec: Dict[str, Any],
        output_dir: Path | str,
        min_gap: float = 20.0,
    ) -> Dict[str, Any]:
        """Generate collision-free .dxf drawing, 100%-matched .xlsx BOM, and .html sign-off report."""
        title_block = spec.get("title_block", {})
        validate_required_fields(title_block, self.REQUIRED_TITLE_FIELDS)

        parts: List[Dict[str, Any]] = spec.get("parts", [])
        if not parts:
            raise ValueError("Specification must include at least one part placement")

        # Apply 1.35x rigid spacing damping if any placements collide
        resolved_parts, damped_moves = detect_and_damp_label_collisions(
            parts, min_gap=min_gap, damping=DAMPING_FACTOR
        )
        post_collisions = count_collisions(resolved_parts, min_gap=min_gap)

        out_dir = Path(output_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        stem = f"{title_block['project_code']}_{title_block['drawing_no']}"
        dxf_path = out_dir / f"{stem}.dxf"
        bom_path = out_dir / f"{stem}_BOM.xlsx"
        html_path = out_dir / f"{stem}_REPORT.html"

        self._write_dxf(dxf_path, title_block, resolved_parts)
        bom_summary = self._write_bom_xlsx(bom_path, title_block, resolved_parts)
        self._write_html_report(html_path, title_block, resolved_parts, bom_summary, damped_moves)

        return {
            "dxf": str(dxf_path),
            "bom_xlsx": str(bom_path),
            "report_html": str(html_path),
            "total_parts": len(resolved_parts),
            "bom_total_qty": sum(bom_summary.values()),
            "damped_moves": damped_moves,
            "post_collisions": post_collisions,
        }

    def _write_dxf(self, dxf_path: Path, title_block: Dict[str, Any], parts: List[Dict[str, Any]]) -> None:
        doc = ezdxf.new("R2010")
        doc.layers.add("PARTS", color=2)
        doc.layers.add("ANNOTATIONS", color=3)
        doc.layers.add("TITLE_BLOCK", color=7)
        msp = doc.modelspace()

        # Draw simple title block frame
        msp.add_lwpolyline([(0, 0), (420, 0), (420, 297), (0, 297), (0, 0)], dxfattribs={"layer": "TITLE_BLOCK"})
        msp.add_text(
            f"{title_block['project_code']} | {title_block['drawing_no']} | {title_block['author']}",
            dxfattribs={"layer": "TITLE_BLOCK", "height": 5.0, "insert": (10, 10)},
        )

        defined = set()
        for p in parts:
            bname = p["block"]
            if bname not in defined:
                blk = doc.blocks.new(name=bname)
                blk.add_lwpolyline([(-5, -5), (5, -5), (5, 5), (-5, 5), (-5, -5)])
                blk.add_attdef("PART_NO", insert=(0, 8), dxfattribs={"height": 2.5})
                defined.add(bname)
            ins = msp.add_blockref(bname, (p["x"], p["y"]), dxfattribs={"layer": "PARTS"})
            ins.add_auto_attribs({"PART_NO": str(p.get("part_no", bname))})
            msp.add_text(
                str(p.get("label", bname)),
                dxfattribs={"layer": "ANNOTATIONS", "height": 2.5, "insert": (p["x"] + 6, p["y"])},
            )
        doc.saveas(str(dxf_path))

    def _write_bom_xlsx(self, bom_path: Path, title_block: Dict[str, Any], parts: List[Dict[str, Any]]) -> Dict[str, int]:
        counts: Dict[str, int] = {}
        part_nos: Dict[str, str] = {}
        for p in parts:
            b = p["block"]
            counts[b] = counts.get(b, 0) + 1
            part_nos[b] = str(p.get("part_no", b))

        wb = Workbook()
        ws = wb.active
        ws.title = "BOM"
        ws.append(["Project", title_block["project_code"], "Drawing", title_block["drawing_no"]])
        ws.append(["Block Name", "Part Number", "Quantity"])
        for b, qty in sorted(counts.items()):
            ws.append([b, part_nos[b], qty])
        wb.save(str(bom_path))
        return counts

    def _write_html_report(
        self,
        html_path: Path,
        title_block: Dict[str, Any],
        parts: List[Dict[str, Any]],
        bom_summary: Dict[str, int],
        damped_moves: int,
    ) -> None:
        rows = "".join(
            f"<tr><td>{b}</td><td>{q}</td></tr>" for b, q in sorted(bom_summary.items())
        )
        html = (
            "<!DOCTYPE html><html lang='en'><head><meta charset='UTF-8'>"
            f"<title>{title_block['project_code']} {title_block['drawing_no']}</title>"
            "<style>body{font-family:Arial,sans-serif;background:#F8F7F4;color:#111;padding:32px}"
            "table{border-collapse:collapse;width:100%;margin-top:16px}"
            "th,td{border:1px solid #333;padding:8px 12px;text-align:left}</style></head><body>"
            f"<h1>{title_block['project_code']} - {title_block['drawing_no']}</h1>"
            f"<p>Author: {title_block['author']} | Total Parts: {len(parts)} | 1.35x Damping Moves: {damped_moves}</p>"
            f"<table><thead><tr><th>Block</th><th>Quantity</th></tr></thead><tbody>{rows}</tbody></table>"
            "</body></html>"
        )
        html_path.write_text(html, encoding="utf-8")
