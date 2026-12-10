"""
MOD_AUTOCAD_DRAWING_INSPECTOR - Drawing Inspection & Structural Deconstruction Operator
Executes 5-Step Macro-to-Micro Architectural Deconstruction of AutoCAD Drawings
incorporating ASME Y14.5 / ISO 1101 GD&T, Dimensional Fits (ISO 286), and Surface Roughness (ISO 1302).
"""
import re
from typing import Dict, List, Any, Optional
import json
import hashlib
from pydantic import BaseModel, Field


class DimensionalFit(BaseModel):
    nominal_size: Optional[float] = None
    hole_tolerance: Optional[str] = None
    shaft_tolerance: Optional[str] = None
    fit_type: str = "CLEARANCE"  # CLEARANCE, TRANSITION, INTERFERENCE
    raw_annotation: str


class SurfaceRoughness(BaseModel):
    parameter: str = "Ra"
    value_um: float
    machining_category: str  # ROUGH_MACHINING, MATING_STRUCTURAL, SLIDING_SEAL, MIRROR_POLISH
    raw_annotation: str


class GDAndTControlFrame(BaseModel):
    characteristic: str  # FLATNESS, STRAIGHTNESS, PERPENDICULARITY, PARALLELISM, POSITION, RUNOUT, etc.
    category: str        # FORM, ORIENTATION, LOCATION, RUNOUT, PROFILE
    tolerance_value: float
    material_condition: Optional[str] = "RFS"  # MMC, LMC, RFS
    datum_references: List[str] = []
    raw_annotation: str


class TitleBlockInfo(BaseModel):
    drawing_name: str
    project_code: str
    scale: str
    revision: str
    units: str = "mm"
    designer: str
    approver: str


class LayerInspectionResult(BaseModel):
    total_layers: int
    active_layers: List[str]
    has_outline: bool
    has_centerlines: bool
    has_dimensions: bool
    is_compliant: bool


class SpaceVerificationResult(BaseModel):
    has_model_space: bool
    layout_count: int
    section_cuts_valid: bool
    mismatched_callouts: List[str] = []


class TechnicalNotesResult(BaseModel):
    material_specified: bool
    surface_finish_specified: bool
    tolerance_standard: str
    notes_count: int
    fits_detected: List[DimensionalFit] = []
    roughness_detected: List[SurfaceRoughness] = []
    gdt_frames_detected: List[GDAndTControlFrame] = []


class BalloonBOMResult(BaseModel):
    balloon_ids: List[int]
    bom_item_ids: List[int]
    unreferenced_balloons: List[int] = []
    missing_balloons: List[int] = []
    is_parity_clean: bool


class FullDrawingAuditReport(BaseModel):
    module: str = "MOD_AUTOCAD_DRAWING_INSPECTOR"
    title_block: TitleBlockInfo
    layers: LayerInspectionResult
    spaces: SpaceVerificationResult
    technical_notes: TechnicalNotesResult
    balloon_bom: BalloonBOMResult
    overall_status: str
    audit_hash: str


class AutoCADDrawingInspector:
    """Core 5-Step Inspector Engine with GD&T and Fits Decoders."""
    def __init__(self):
        self._cache = {}

    def inspect_step1_title_block(self, data: Dict[str, Any]) -> TitleBlockInfo:
        return TitleBlockInfo(**data)

    def inspect_step2_layers(self, layers_list: List[str]) -> LayerInspectionResult:
        upper = [l.upper() for l in layers_list]
        has_outline = any("OUTLINE" in l or "CONT" in l for l in upper)
        has_center = any("CENTER" in l for l in upper)
        has_dim = any("DIM" in l for l in upper)
        return LayerInspectionResult(
            total_layers=len(layers_list),
            active_layers=layers_list,
            has_outline=has_outline,
            has_centerlines=has_center,
            has_dimensions=has_dim,
            is_compliant=(has_outline and has_dim)
        )

    def inspect_step3_spaces(self, model_entities: int, layouts: List[str], section_cuts: List[str], callouts: List[str]) -> SpaceVerificationResult:
        mismatched = [s for s in section_cuts if s not in callouts]
        return SpaceVerificationResult(
            has_model_space=(model_entities > 0),
            layout_count=len(layouts),
            section_cuts_valid=(len(mismatched) == 0),
            mismatched_callouts=mismatched
        )

    def parse_fits(self, text: str) -> List[DimensionalFit]:
        """Parses ISO 286 fits like '50H7/g6' or 'H7/p6'."""
        fits = []
        # Pattern for fit pairs like 50H7/g6 or H7/k6
        pattern = re.compile(r'(?:[ϕΦ]?(\d+(?:\.\d+)?)\s*)?([A-Z]{1,2}\d+)/([a-z]{1,2}\d+)')
        for match in pattern.finditer(text):
            nom_str, hole, shaft = match.groups()
            nominal = float(nom_str) if nom_str else None
            # Determine fit type based on shaft tolerance class
            shaft_letter = re.match(r'[a-z]+', shaft).group(0).lower()
            if shaft_letter in ['a', 'b', 'c', 'cd', 'd', 'e', 'ef', 'f', 'fg', 'g', 'h']:
                fit_type = "CLEARANCE"
            elif shaft_letter in ['j', 'js', 'k', 'm', 'n']:
                fit_type = "TRANSITION"
            else:
                fit_type = "INTERFERENCE"

            fits.append(DimensionalFit(
                nominal_size=nominal,
                hole_tolerance=hole,
                shaft_tolerance=shaft,
                fit_type=fit_type,
                raw_annotation=match.group(0)
            ))
        return fits

    def parse_roughness(self, text: str) -> List[SurfaceRoughness]:
        """Parses Ra surface roughness values and maps to machining categories."""
        roughness_items = []
        pattern = re.compile(r'Ra\s*([0-9]+(?:\.[0-9]+)?)\s*(?:um|µm)?', re.IGNORECASE)
        for match in pattern.finditer(text):
            val = float(match.group(1))
            if val >= 6.3:
                cat = "ROUGH_MACHINING"
            elif val >= 1.6:
                cat = "MATING_STRUCTURAL"
            elif val >= 0.4:
                cat = "SLIDING_SEAL"
            else:
                cat = "MIRROR_POLISH"

            roughness_items.append(SurfaceRoughness(
                parameter="Ra",
                value_um=val,
                machining_category=cat,
                raw_annotation=match.group(0)
            ))
        return roughness_items

    def parse_gdt_frames(self, text: str) -> List[GDAndTControlFrame]:
        """Parses ASME Y14.5 / ISO 1101 GD&T annotations and Feature Control Frames."""
        frames = []
        # Support bracketed notation: [Characteristic | Tolerance(Condition) | Datums...]
        # e.g., [Position | 0.05(M) | A | B | C] or [Perpendicularity | 0.02 | A]
        bracket_pattern = re.compile(r'\[\s*([A-Za-z\s]+)\s*\|\s*([0-9\.]+)(?:\(([MLF])\))?\s*(?:\|\s*([^\]]+))?\]')
        for match in bracket_pattern.finditer(text):
            char_name, tol_val, cond_letter, datums_str = match.groups()
            char_clean = char_name.strip().upper()
            cond_map = {"M": "MMC", "L": "LMC", "F": "RFS"}
            cond = cond_map.get(cond_letter, "RFS") if cond_letter else "RFS"
            datums = [d.strip() for d in datums_str.split('|')] if datums_str else []

            # Map category
            if char_clean in ["FLATNESS", "STRAIGHTNESS", "CIRCULARITY", "CYLINDRICITY"]:
                cat = "FORM"
            elif char_clean in ["PERPENDICULARITY", "PARALLELISM", "ANGULARITY"]:
                cat = "ORIENTATION"
            elif char_clean in ["POSITION", "CONCENTRICITY", "SYMMETRY"]:
                cat = "LOCATION"
            elif "RUNOUT" in char_clean:
                cat = "RUNOUT"
            elif "PROFILE" in char_clean:
                cat = "PROFILE"
            else:
                cat = "GEOMETRIC"

            frames.append(GDAndTControlFrame(
                characteristic=char_clean,
                category=cat,
                tolerance_value=float(tol_val),
                material_condition=cond,
                datum_references=datums,
                raw_annotation=match.group(0)
            ))
        return frames

    def inspect_step4_notes(self, notes: List[str]) -> TechnicalNotesResult:
        full_text = " ".join(notes)
        notes_str = full_text.lower()
        mat = any(k in notes_str for k in ["material", "sus304", "steel", "aluminum", "材質", "42crmo4"])
        finish = any(k in notes_str for k in ["finish", "ra", "anodize", "surface", "表面處理"])
        tol = "ISO 2768-m" if "iso 2768" in notes_str else "General Tolerance ±0.1mm"

        # Enhanced GD&T, Fits, and Roughness decoders
        fits = self.parse_fits(full_text)
        roughness = self.parse_roughness(full_text)
        gdt = self.parse_gdt_frames(full_text)

        return TechnicalNotesResult(
            material_specified=mat,
            surface_finish_specified=(finish or len(roughness) > 0),
            tolerance_standard=tol,
            notes_count=len(notes),
            fits_detected=fits,
            roughness_detected=roughness,
            gdt_frames_detected=gdt
        )

    def inspect_step5_balloons_bom(self, balloon_ids: List[int], bom_ids: List[int]) -> BalloonBOMResult:
        b_set = set(balloon_ids)
        bom_set = set(bom_ids)
        unreferenced = sorted(list(b_set - bom_set))
        missing = sorted(list(bom_set - b_set))
        return BalloonBOMResult(
            balloon_ids=balloon_ids,
            bom_item_ids=bom_ids,
            unreferenced_balloons=unreferenced,
            missing_balloons=missing,
            is_parity_clean=(len(unreferenced) == 0 and len(missing) == 0)
        )

    def run_full_5step_audit(self, mock_drawing_dataset: Dict[str, Any]) -> FullDrawingAuditReport:
        t_block = self.inspect_step1_title_block(mock_drawing_dataset["title_block"])
        layers = self.inspect_step2_layers(mock_drawing_dataset["layers"])
        spaces = self.inspect_step3_spaces(
            mock_drawing_dataset["model_entity_count"],
            mock_drawing_dataset["layouts"],
            mock_drawing_dataset["section_cuts"],
            mock_drawing_dataset["callouts"]
        )
        notes = self.inspect_step4_notes(mock_drawing_dataset["technical_notes"])
        bom = self.inspect_step5_balloons_bom(
            mock_drawing_dataset["balloon_ids"],
            mock_drawing_dataset["bom_ids"]
        )

        all_ok = (layers.is_compliant and spaces.section_cuts_valid and notes.material_specified and bom.is_parity_clean)
        status = "PASSED_ASIL_D_INSPECTION" if all_ok else "ACTION_REQUIRED_ANOMALIES_DETECTED"

        # Canonical WORM hash
        canonical = json.dumps({
            "title": t_block.model_dump(),
            "layers": layers.model_dump(),
            "spaces": spaces.model_dump(),
            "notes": notes.model_dump(),
            "bom": bom.model_dump(),
            "status": status
        }, sort_keys=True)
        h = hashlib.sha256(canonical.encode("utf-8")).hexdigest()

        return FullDrawingAuditReport(
            title_block=t_block,
            layers=layers,
            spaces=spaces,
            technical_notes=notes,
            balloon_bom=bom,
            overall_status=status,
            audit_hash=h
        )

    def purge_zdr(self):
        self._cache.clear()
