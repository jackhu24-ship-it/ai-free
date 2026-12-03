"""Track A: PG-MOD-36-AUTOCAD-DOC-VAULT 4-Phase Closed-Loop State Machine."""
from __future__ import annotations
import json
import shutil
from pathlib import Path
from typing import Any, Dict, List, Optional

from src.engine.cad_extractor import CADExtractor
from src.engine.doc_synthesizer import DocSynthesizer
from src.kernels.integrity_gate_kernel import freeze_readonly_snapshot, zdr_2pass_wipe


class AutoCADDocVaultRunner:
    def __init__(
        self,
        vault_root: Path | str,
        scratch_dir: Path | str,
        audit_dir: Path | str,
        schema_mapping_path: Optional[Path | str] = None,
    ):
        self.vault_root = Path(vault_root)
        self.scratch_dir = Path(scratch_dir)
        self.audit_dir = Path(audit_dir)
        self.golden_dir = self.vault_root / "golden_samples"
        self.schema = (
            json.loads(Path(schema_mapping_path).read_text(encoding="utf-8-sig"))
            if schema_mapping_path and Path(schema_mapping_path).exists()
            else {}
        )
        self.extractor = CADExtractor(self.vault_root, schema_mapping=self.schema)
        self.synthesizer = DocSynthesizer(self.vault_root)

    def _phase1_ingress(self, source_files: List[Path | str]) -> List[Dict[str, Any]]:
        """Freeze source files as read-only golden snapshots and copy into isolated scratch dir."""
        self.scratch_dir.mkdir(parents=True, exist_ok=True)
        frozen = []
        for sf in source_files:
            snap = freeze_readonly_snapshot(sf, self.golden_dir)
            scratch_copy = self.scratch_dir / Path(sf).name
            shutil.copy2(snap["snapshot"], scratch_copy)
            snap["scratch_copy"] = str(scratch_copy)
            frozen.append(snap)
        return frozen

    def _phase2_staging(self, frozen_records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Extract blocks, attributes, layers, and wire lengths from scratch copies into vault_ssot."""
        return [self.extractor.extract_dxf(r["scratch_copy"]) for r in frozen_records]

    def _phase3_compute(self, project_spec: Dict[str, Any], output_dir: Path | str) -> Dict[str, Any]:
        """Synthesize collision-free .dxf, matched .xlsx BOM, and .html report."""
        return self.synthesizer.synthesize_package(project_spec, output_dir)

    def _phase4_governance(self) -> Dict[str, Any]:
        """2-Pass ZDR wipe on scratch_dir (0.00 MB residual) + WORM SHA-256 receipt."""
        return zdr_2pass_wipe(self.scratch_dir, self.audit_dir)

    def run_pipeline(
        self,
        source_files: List[Path | str],
        project_spec: Dict[str, Any],
        output_dir: Path | str,
    ) -> Dict[str, Any]:
        try:
            frozen = self._phase1_ingress(source_files)
            extracted = self._phase2_staging(frozen)
            deliverables = self._phase3_compute(project_spec, output_dir)
            result = {
                "frozen": frozen,
                "extracted": extracted,
                "deliverables": deliverables,
            }
        finally:
            zdr = self._phase4_governance()
        result["zdr"] = zdr
        return result
