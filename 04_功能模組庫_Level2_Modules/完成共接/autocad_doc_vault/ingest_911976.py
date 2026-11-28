"""Real Ingestion Script for 911976-MOTION (.bak / .dwg / .dxf) -> PG-MOD-36 Vault -> PG-MOD-32 12p Deck.

Usage:
    python ingest_911976.py [optional_path_to_dxf_dwg_or_bak]
"""
from __future__ import annotations
import os
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from src.engine.cad_to_report_bridge import CADToReportBridge  # noqa: E402
from src.runner import AutoCADDocVaultRunner  # noqa: E402

DEFAULT_DXF = ROOT / "vault_ssot" / "golden_samples" / "911976-MOTION_FROZEN.dxf"
DIST_DIR = ROOT / "dist_output"
OUT_HTML = DIST_DIR / "911976_MOTION_12P_DECK.html"


def try_convert_dwg_to_dxf_via_autocad_com(src_path: Path, out_dxf: Path) -> bool:
    """Convert a .dwg/.bak copy to .dxf headlessly via AutoCAD 2021 accoreconsole.exe (zero GUI dialogs)."""
    import subprocess
    console_candidates = [
        Path(r"C:\Program Files\Autodesk\AutoCAD 2021\accoreconsole.exe"),
        Path(r"C:\Program Files\Autodesk\AutoCAD 2022\accoreconsole.exe"),
        Path(r"C:\Program Files\Autodesk\AutoCAD 2023\accoreconsole.exe"),
        Path(r"C:\Program Files\Autodesk\AutoCAD 2024\accoreconsole.exe"),
    ]
    console = next((p for p in console_candidates if p.exists()), None)
    tmp_dwg = out_dxf.with_suffix(".dwg")
    shutil.copy2(src_path, tmp_dwg)
    try:
        if console is not None:
            scr = out_dxf.with_suffix(".scr")
            # DXFOUT in AutoCAD console: filename, Version -> 2018, Enter
            scr.write_text(f'_DXFOUT\n"{out_dxf}"\nV\n2018\n16\n_QUIT\n_Y\n', encoding="utf-8")
            proc = subprocess.run(
                [str(console), "/i", str(tmp_dwg), "/s", str(scr), "/l", "en-US"],
                capture_output=True,
                text=True,
                errors="replace",
                timeout=60,
            )
            scr.unlink(missing_ok=True)
            if out_dxf.exists() and out_dxf.stat().st_size > 0:
                return True
            print(f"[ACCORE-WARN] rc={proc.returncode} out={proc.stdout[-300:]}")
        return False
    except Exception as exc:
        print(f"[CONVERT-ERR] {exc}")
        return False
    finally:
        if tmp_dwg.exists():
            tmp_dwg.unlink(missing_ok=True)


def run_ingestion(input_path: Path) -> int:
    if not input_path.exists():
        print(f"[INGEST-WAIT] File not found: {input_path}")
        print("Place 911976-MOTION_FROZEN.dxf there (or pass a .dxf/.dwg/.bak path as arg 1).")
        return 2

    tmp = Path(tempfile.mkdtemp(prefix="ingest_911976_"))
    dxf_to_parse = input_path
    if input_path.suffix.lower() in (".bak", ".dwg"):
        converted = tmp / "911976_MOTION_FROZEN.dxf"
        if not try_convert_dwg_to_dxf_via_autocad_com(input_path, converted):
            print("[ACTION-REQUIRED] Binary .bak/.dwg needs AutoCAD SaveAs -> DXF (.dxf) first.")
            return 3
        dxf_to_parse = converted

    runner = AutoCADDocVaultRunner(
        vault_root=ROOT / "vault_ssot",
        scratch_dir=tmp / "scratch",
        audit_dir=ROOT / "assets" / "audit_receipts",
        schema_mapping_path=ROOT / "configs" / "schema_mapping.json",
    )
    # Phase 1 + 2: freeze & extract real DXF
    frozen = runner._phase1_ingress([dxf_to_parse])
    extracted = runner._phase2_staging(frozen)
    primary = extracted[0]

    # Build spec directly from real extracted inserts (never fabricated)
    parts = [
        {"block": ins["block"], "part_no": ins["attribs"].get("PART_NO", ins["block"]),
         "x": ins["x"], "y": ins["y"]}
        for ins in primary["inserts"]
    ] or [{"block": "EMPTY_DRAWING_PLACEHOLDER", "part_no": "N/A", "x": 50.0, "y": 50.0}]

    spec = {
        "title_block": {"project_code": "911976", "drawing_no": "MOTION", "author": "JackHu"},
        "parts": parts,
    }
    deliverables = runner._phase3_compute(spec, DIST_DIR)
    zdr = runner._phase4_governance()
    vault_res = {"frozen": frozen, "extracted": extracted, "deliverables": deliverables, "zdr": zdr}

    deck = CADToReportBridge().build_pitch_deck(
        "911976-MOTION Engineering & BOM Vault",
        vault_res,
        OUT_HTML,
        skin="swiss_minimal",
    )
    print(
        f"[INGEST-PASS] Blocks={len(primary['inserts'])} Layers={len(primary['layers'])} "
        f"Unclassified={len(primary['unclassified_blocks'])} "
        f"Aliases={len(primary.get('block_aliases_applied', {}))} "
        f"TypoFixes={len(primary.get('typo_fixes_applied', []))} "
        f"CatalogParts={primary.get('catalog_parts_matched', {})}"
    )
    print(f"[DECK-READY] {deck['output_html']} (12 slides, ZDR={zdr['status']}, residual={zdr['residual_bytes']}B)")
    return 0


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_DXF
    sys.exit(run_ingestion(target))
