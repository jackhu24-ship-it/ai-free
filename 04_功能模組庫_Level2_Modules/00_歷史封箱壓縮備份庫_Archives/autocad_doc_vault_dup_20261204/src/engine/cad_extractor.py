"""Track B1: Real AutoCAD (.dxf / .dwg) Block, Layer, Attribute & Geometry Extractor using ezdxf."""
from __future__ import annotations
import json
import math
import os
import sqlite3
import stat
from pathlib import Path
from typing import Any, Dict, List, Optional

import ezdxf


class CADExtractor:
    def __init__(self, vault_root: Path | str, schema_mapping: Optional[Dict[str, Any]] = None):
        self.vault_root = Path(vault_root)
        self.blocks_dir = self.vault_root / "blocks_library"
        self.blocks_dir.mkdir(parents=True, exist_ok=True)
        self.schema = schema_mapping or {}
        self.known_blocks = set(self.schema.get("known_blocks", []))
        self.block_aliases: Dict[str, str] = dict(self.schema.get("block_aliases", {}))
        self.text_typo_fixes: Dict[str, str] = dict(self.schema.get("text_typo_fixes", {}))
        self.connector_part_catalog: Dict[str, Any] = dict(self.schema.get("connector_part_catalog", {}))

    def extract_dxf(self, dxf_path: Path | str) -> Dict[str, Any]:
        """Parse a real .dxf file via ezdxf, extract blocks, attributes, layers, and wire lengths."""
        src = Path(dxf_path)
        if src.suffix.lower() == ".dwg":
            raise NotImplementedError(
                "Direct binary .dwg requires converting to .dxf via local AutoCAD COM or ODA Converter first."
            )
        doc = ezdxf.readfile(str(src))
        msp = doc.modelspace()

        layers = [layer.dxf.name for layer in doc.layers]
        block_defs: List[str] = []
        for blk in doc.blocks:
            name = blk.name
            if name.startswith("*"):
                continue
            block_defs.append(name)
            self._export_block_skeleton(doc, name)

        inserts: List[Dict[str, Any]] = []
        unclassified: List[str] = []
        alias_remaps: Dict[str, str] = {}
        for ent in msp.query("INSERT"):
            raw_bname = ent.dxf.name
            bname = self.block_aliases.get(raw_bname, raw_bname)
            if bname != raw_bname:
                alias_remaps[raw_bname] = bname
            pos = ent.dxf.insert
            attribs = {a.dxf.tag: a.dxf.text for a in ent.attribs}
            inserts.append({
                "block": bname,
                "raw_block": raw_bname,
                "layer": ent.dxf.layer,
                "x": round(float(pos.x), 3),
                "y": round(float(pos.y), 3),
                "attribs": attribs,
            })
            if self.known_blocks and bname not in self.known_blocks and bname not in unclassified:
                unclassified.append(bname)

        texts: List[Dict[str, Any]] = []
        typo_fixes_applied: List[Dict[str, str]] = []
        catalog_hits: Dict[str, int] = {}
        sorted_typos = sorted(self.text_typo_fixes.items(), key=lambda kv: -len(kv[0]))
        for ent in msp.query("TEXT MTEXT"):
            raw_txt = ent.dxf.text if ent.dxftype() == "TEXT" else ent.text
            fixed_txt = raw_txt
            for bad, good in sorted_typos:
                if bad in fixed_txt:
                    fixed_txt = fixed_txt.replace(bad, good)
            if fixed_txt != raw_txt:
                typo_fixes_applied.append({
                    "layer": ent.dxf.layer,
                    "before": raw_txt,
                    "after": fixed_txt,
                })
            for part_no in self.connector_part_catalog:
                if part_no in fixed_txt:
                    catalog_hits[part_no] = catalog_hits.get(part_no, 0) + 1
            texts.append({"type": ent.dxftype(), "layer": ent.dxf.layer, "text": fixed_txt})

        wire_lengths: Dict[str, float] = {}
        for ent in msp.query("LINE"):
            s, e = ent.dxf.start, ent.dxf.end
            length = math.hypot(e.x - s.x, e.y - s.y)
            lyr = ent.dxf.layer
            wire_lengths[lyr] = round(wire_lengths.get(lyr, 0.0) + length, 3)

        bom_counts: Dict[str, int] = {}
        for ins in inserts:
            bom_counts[ins["block"]] = bom_counts.get(ins["block"], 0) + 1

        record = {
            "source_file": src.name,
            "dxf_version": doc.dxfversion,
            "layers": layers,
            "block_definitions": block_defs,
            "inserts": inserts,
            "bom_counts": bom_counts,
            "unclassified_blocks": unclassified,
            "block_aliases_applied": alias_remaps,
            "typo_fixes_applied": typo_fixes_applied,
            "catalog_parts_matched": catalog_hits,
            "texts": texts,
            "wire_lengths_by_layer": wire_lengths,
        }
        self._persist_to_vault(record)
        return record

    def _export_block_skeleton(self, src_doc, block_name: str) -> Path:
        """Freeze a standalone read-only .dxf block skeleton into vault_ssot/blocks_library/."""
        out = self.blocks_dir / f"{block_name}.dxf"
        if out.exists():
            os.chmod(out, stat.S_IWRITE | stat.S_IREAD)
        new_doc = ezdxf.new("R2010")
        new_blk = new_doc.blocks.new(name=block_name)
        src_blk = src_doc.blocks.get(block_name)
        for ent in src_blk:
            if ent.dxftype() == "LINE":
                new_blk.add_line(ent.dxf.start, ent.dxf.end)
            elif ent.dxftype() == "CIRCLE":
                new_blk.add_circle(ent.dxf.center, ent.dxf.radius)
            elif ent.dxftype() == "LWPOLYLINE":
                new_blk.add_lwpolyline(list(ent.get_points()))
        new_doc.saveas(str(out))
        os.chmod(out, stat.S_IREAD)
        return out

    def _persist_to_vault(self, record: Dict[str, Any]) -> None:
        json_path = self.vault_root / "vault_params.json"
        existing = json.loads(json_path.read_text(encoding="utf-8")) if json_path.exists() else []
        existing = [r for r in existing if r.get("source_file") != record["source_file"]]
        existing.append(record)
        json_path.write_text(json.dumps(existing, indent=2, ensure_ascii=False), encoding="utf-8")

        db_path = self.vault_root / "vault_params.db"
        with sqlite3.connect(str(db_path)) as conn:
            conn.execute("PRAGMA journal_mode=WAL;")
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS extracted_drawings (
                    source_file TEXT PRIMARY KEY,
                    dxf_version TEXT,
                    block_count INTEGER,
                    unclassified_json TEXT,
                    bom_json TEXT,
                    payload_json TEXT
                );
                """
            )
            conn.execute(
                "INSERT OR REPLACE INTO extracted_drawings VALUES (?, ?, ?, ?, ?, ?);",
                (
                    record["source_file"],
                    record["dxf_version"],
                    len(record["inserts"]),
                    json.dumps(record["unclassified_blocks"], ensure_ascii=False),
                    json.dumps(record["bom_counts"], ensure_ascii=False),
                    json.dumps(record, ensure_ascii=False),
                ),
            )
