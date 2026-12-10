"""Track B2: Real OpenXML (.pptx) Blank-Master Sanitizer & Zero-Drift TextBox Rebuilder."""
from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, PP_PLACEHOLDER
from pptx.enum.text import MSO_AUTO_SIZE, PP_ALIGN
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.oxml.ns import qn
from pptx.util import Cm, Pt

from src.kernels.pptx_hygiene_kernel import (
    DAMPING_FACTOR,
    MAX_MORPH_SEC,
    MAX_NODES_PER_SLIDE,
    MIN_BODY_PT,
    MIN_HERO_KPI_PT,
    MIN_MORPH_SEC,
    MIN_TITLE_PT,
    MIN_WCAG_CONTRAST,
    MIN_WHITESPACE_RATIO,
    OPTIMAL_MORPH_SEC,
    THEME_SKINS,
    TITLE_SAFE_RATIO,
    PPTXIngressError,
    align_dual_comparison_cards,
    align_left_flush,
    audit_fullbleed_scrim,
    audit_slide_whitespace_and_nodes,
    clamp_box_to_safe_zone,
    compress_macro_topology,
    compute_16x9_fill_crop_box,
    compute_master_safe_guides,
    damp_vertical_overlaps,
    distribute_vertically,
    enforce_font_floor,
    enforce_wcag_contrast,
    optimize_morph_and_pacing,
    safe_zone_bounds,
)

P15_NS = "http://schemas.microsoft.com/office/powerpoint/2012/main"
P14_NS = "http://schemas.microsoft.com/office/powerpoint/2010/main"
P159_NS = "http://schemas.microsoft.com/office/powerpoint/2015/09/main"
MC_NS = "http://schemas.openxmlformats.org/markup-compatibility/2006"
P15_GUIDE_EXT_URI = "{27BBF7A9-D28A-43E2-9157-89F5C28E452F}"


def inject_morph_transition(slide, duration_sec: float = OPTIMAL_MORPH_SEC) -> int:
    """EP08: Inject real PowerPoint Morph transition (<p159:morph option='byObject'/>) with 0.45-0.75s duration."""
    clamped_sec = duration_sec if (MIN_MORPH_SEC <= duration_sec <= MAX_MORPH_SEC) else OPTIMAL_MORPH_SEC
    dur_ms = int(round(clamped_sec * 1000))
    sld = slide._element
    for old in list(sld.findall(qn("p:transition"))):
        sld.remove(old)
    trans = etree.SubElement(
        sld,
        qn("p:transition"),
        nsmap={"p14": P14_NS, "mc": MC_NS, "p159": P159_NS},
    )
    trans.set("spd", "med")
    trans.set(f"{{{P14_NS}}}dur", str(dur_ms))
    ac = etree.SubElement(trans, f"{{{MC_NS}}}AlternateContent")
    choice = etree.SubElement(ac, f"{{{MC_NS}}}Choice", Requires="p159")
    etree.SubElement(choice, f"{{{P159_NS}}}morph", option="byObject")
    fb = etree.SubElement(ac, f"{{{MC_NS}}}Fallback")
    etree.SubElement(fb, qn("p:fade"))
    return dur_ms


def assign_morph_anchor(shape, anchor_name: str) -> str:
    """EP08: Assign PowerPoint Selection Pane !!ObjectName for cross-slide Morph pairing."""
    clean = f"!!{anchor_name.lstrip('!') or 'HeroNode'}"
    shape.name = clean
    return clean


def count_morph_transitions(prs: Presentation) -> int:
    """Count slides equipped with real <p159:morph> OpenXML transitions."""
    cnt = 0
    for slide in prs.slides:
        if slide._element.findall(f".//{{{P159_NS}}}morph"):
            cnt += 1
    return cnt


def inject_master_safe_guides(prs: Presentation, safe_ratio: float = TITLE_SAFE_RATIO) -> List[Dict[str, Any]]:
    """EP03: Inject 4 real 80% Title Safe Drawing Guides (<p15:sldGuideLst>) into Slide Master XML."""
    guides = compute_master_safe_guides(int(prs.slide_width), int(prs.slide_height), safe_ratio)
    master_el = prs.slide_master._element
    ext_lst = master_el.find(qn("p:extLst"))
    if ext_lst is None:
        ext_lst = etree.SubElement(master_el, qn("p:extLst"))
    # Remove any previous guide extension so operation is idempotent
    for ext in list(ext_lst.findall(qn("p:ext"))):
        if ext.get("uri") == P15_GUIDE_EXT_URI:
            ext_lst.remove(ext)
    ext = etree.SubElement(ext_lst, qn("p:ext"), uri=P15_GUIDE_EXT_URI)
    guide_lst = etree.SubElement(ext, f"{{{P15_NS}}}sldGuideLst")
    for g in guides:
        attrs = {"id": str(g["id"]), "pos": str(g["pos_8pt"])}
        if g["orient"] == "horz":
            attrs["orient"] = "horz"
        g_el = etree.SubElement(guide_lst, f"{{{P15_NS}}}guide", **attrs)
        clr = etree.SubElement(g_el, f"{{{P15_NS}}}clr")
        etree.SubElement(clr, qn("a:srgbClr"), val="FF4F00")
    return guides


def count_master_guides(prs: Presentation) -> int:
    """Count real <p15:guide> elements locked in the Slide Master."""
    master_el = prs.slide_master._element
    ext_lst = master_el.find(qn("p:extLst"))
    if ext_lst is None:
        return 0
    for ext in ext_lst.findall(qn("p:ext")):
        if ext.get("uri") == P15_GUIDE_EXT_URI:
            gl = ext.find(f"{{{P15_NS}}}sldGuideLst")
            if gl is not None:
                return len(gl.findall(f"{{{P15_NS}}}guide"))
    return 0

TITLE_PH_TYPES = {
    PP_PLACEHOLDER.TITLE,
    PP_PLACEHOLDER.CENTER_TITLE,
    PP_PLACEHOLDER.VERTICAL_TITLE,
}

CHROME_PH_TYPES = {
    PP_PLACEHOLDER.DATE,
    PP_PLACEHOLDER.FOOTER,
    PP_PLACEHOLDER.SLIDE_NUMBER,
    PP_PLACEHOLDER.HEADER,
}


def _layout_content_placeholder_count(layout) -> int:
    """Count non-chrome (title/body/object) placeholders in a slide layout."""
    cnt = 0
    for ph in layout.placeholders:
        try:
            if ph.placeholder_format.type in CHROME_PH_TYPES:
                continue
        except Exception:
            pass
        cnt += 1
    return cnt


def _has_autofit_trap(shape) -> bool:
    if not shape.has_text_frame:
        return False
    txBody = shape.text_frame._txBody
    bodyPr = txBody.find(qn("a:bodyPr"))
    if bodyPr is None:
        return False
    return (bodyPr.find(qn("a:normAutofit")) is not None) or (bodyPr.find(qn("a:spAutoFit")) is not None)


def _extract_effective_font_pt(shape, is_title: bool) -> float:
    if shape.has_text_frame:
        for para in shape.text_frame.paragraphs:
            if para.font.size is not None:
                return float(para.font.size.pt)
            for run in para.runs:
                if run.font.size is not None:
                    return float(run.font.size.pt)
    return MIN_TITLE_PT if is_title else MIN_BODY_PT


def _find_blank_layout(prs: Presentation):
    """Locate the true Blank Slide Layout (0 title/content placeholders)."""
    for layout in prs.slide_layouts:
        if _layout_content_placeholder_count(layout) == 0:
            return layout
    return min(prs.slide_layouts, key=_layout_content_placeholder_count)


def _rebind_slide_to_layout(slide, blank_layout) -> None:
    """Rebind a slide's OpenXML slideLayout relationship to the true Blank Layout."""
    slide_part = slide.part
    for rel_id, rel in list(slide_part.rels.items()):
        if rel.reltype == RT.SLIDE_LAYOUT:
            slide_part.drop_rel(rel_id)
    slide_part.relate_to(blank_layout.part, RT.SLIDE_LAYOUT)


def audit_presentation(pptx_path: Path | str, safe_ratio: float = TITLE_SAFE_RATIO) -> Dict[str, Any]:
    """Audit a real .pptx file for placeholder traps, ghost frames, autofit traps, and typography violations."""
    src = Path(pptx_path)
    if not src.exists() or src.suffix.lower() != ".pptx":
        raise PPTXIngressError(f"Invalid .pptx file path: {src}")
    try:
        prs = Presentation(str(src))
    except Exception as exc:
        raise PPTXIngressError(f"Failed to parse .pptx OpenXML package: {exc}") from exc

    slide_w, slide_h = int(prs.slide_width), int(prs.slide_height)
    min_x, min_y, max_x, max_y = safe_zone_bounds(slide_w, slide_h, safe_ratio)

    placeholder_count = 0
    ghost_placeholder_count = 0
    autofit_trap_count = 0
    font_violations = 0
    out_of_safe_zone = 0
    non_blank_layouts = 0

    for slide in prs.slides:
        if _layout_content_placeholder_count(slide.slide_layout) > 0:
            non_blank_layouts += 1
        for shape in slide.shapes:
            is_ph = bool(shape.is_placeholder)
            is_title = False
            if is_ph:
                placeholder_count += 1
                try:
                    is_title = shape.placeholder_format.type in TITLE_PH_TYPES
                except Exception:
                    is_title = False
                txt = shape.text_frame.text.strip() if shape.has_text_frame else ""
                if not txt:
                    ghost_placeholder_count += 1
            if _has_autofit_trap(shape):
                autofit_trap_count += 1
            if shape.has_text_frame and shape.text_frame.text.strip():
                pt = _extract_effective_font_pt(shape, is_title)
                floor = MIN_TITLE_PT if is_title else MIN_BODY_PT
                if pt < floor:
                    font_violations += 1
                left, top, w, h = int(shape.left), int(shape.top), int(shape.width), int(shape.height)
                if left < min_x - 1000 or top < min_y - 1000 or (left + w) > max_x + 1000 or (top + h) > max_y + 1000:
                    out_of_safe_zone += 1

    return {
        "file": src.name,
        "total_slides": len(prs.slides),
        "non_blank_layouts": non_blank_layouts,
        "placeholder_count": placeholder_count,
        "ghost_placeholder_count": ghost_placeholder_count,
        "autofit_trap_count": autofit_trap_count,
        "font_violations": font_violations,
        "out_of_safe_zone_count": out_of_safe_zone,
        "master_guides_count": count_master_guides(prs),
        "morph_transitions_count": count_morph_transitions(prs),
    }


class PPTXLayoutSanitizer:
    """Zero-Drift Blank-Master .pptx Sanitizer & EP01-EP04 Precision Engine (v4.0.0)."""

    def __init__(
        self,
        safe_ratio: float = TITLE_SAFE_RATIO,
        damping: float = DAMPING_FACTOR,
        default_font: str = "Microsoft JhengHei",
        align_left: bool = True,
        distribute_v: bool = True,
        skin: Optional[str] = None,
        enforce_wcag: bool = True,
    ):
        self.safe_ratio = safe_ratio
        self.damping = damping
        self.default_font = default_font
        self.align_left = align_left
        self.distribute_v = distribute_v
        self.skin = skin
        self.enforce_wcag = enforce_wcag

    def sanitize(self, input_pptx: Path | str, output_pptx: Path | str) -> Dict[str, Any]:
        src = Path(input_pptx)
        dst = Path(output_pptx)
        prs = Presentation(str(src))
        slide_w, slide_h = int(prs.slide_width), int(prs.slide_height)
        blank_layout = _find_blank_layout(prs)

        purged_placeholders = 0
        dropped_ghosts = 0
        rebuilt_textboxes = 0
        clamped_boxes = 0
        damped_moves = 0
        left_aligned_count = 0
        v_distributed_count = 0

        for slide in prs.slides:
            extracted_boxes: List[Dict[str, Any]] = []
            existing_tb_shapes = []
            ph_elements_to_remove = []

            for shape in list(slide.shapes):
                if shape.is_placeholder:
                    purged_placeholders += 1
                    ph_elements_to_remove.append(shape._element)
                    try:
                        is_title = shape.placeholder_format.type in TITLE_PH_TYPES
                    except Exception:
                        is_title = False

                    lines = []
                    if shape.has_text_frame:
                        for p in shape.text_frame.paragraphs:
                            t = p.text.strip()
                            if t:
                                lines.append(t)
                    if not lines:
                        dropped_ghosts += 1
                        continue

                    raw_pt = _extract_effective_font_pt(shape, is_title)
                    safe_pt = enforce_font_floor(raw_pt, is_title)
                    box = {
                        "left": int(shape.left),
                        "top": int(shape.top),
                        "width": int(shape.width),
                        "height": int(shape.height),
                        "lines": lines,
                        "font_pt": safe_pt,
                        "is_title": is_title,
                    }
                    box, was_clamped = clamp_box_to_safe_zone(box, slide_w, slide_h, self.safe_ratio)
                    if was_clamped:
                        clamped_boxes += 1
                    extracted_boxes.append(box)
                elif shape.has_text_frame:
                    # Sanitize existing independent textboxes: disable autofit, lock font, left-align, safe zone
                    tf = shape.text_frame
                    tf.auto_size = MSO_AUTO_SIZE.NONE
                    bodyPr = tf._txBody.find(qn("a:bodyPr"))
                    if bodyPr is not None:
                        for tag in ("a:normAutofit", "a:spAutoFit"):
                            el = bodyPr.find(qn(tag))
                            if el is not None:
                                bodyPr.remove(el)
                    for para in tf.paragraphs:
                        para.alignment = PP_ALIGN.LEFT
                        for run in para.runs:
                            cur_pt = float(run.font.size.pt) if run.font.size else None
                            run.font.size = Pt(enforce_font_floor(cur_pt, is_title=False))
                            if self.default_font:
                                run.font.name = self.default_font
                    box = {
                        "left": int(shape.left),
                        "top": int(shape.top),
                        "width": int(shape.width),
                        "height": int(shape.height),
                    }
                    box, was_clamped = clamp_box_to_safe_zone(box, slide_w, slide_h, self.safe_ratio)
                    if was_clamped:
                        clamped_boxes += 1
                    existing_tb_shapes.append((shape, box))

            # Remove all placeholder XML nodes
            for el in ph_elements_to_remove:
                parent = el.getparent()
                if parent is not None:
                    parent.remove(el)

            # Resolve vertical collisions with 1.35x rigid spacing damping
            damped_boxes, moves = damp_vertical_overlaps(
                extracted_boxes, slide_w, slide_h, self.safe_ratio, self.damping
            )
            damped_moves += moves

            # Rebuild non-empty placeholders as clean independent TextBoxes
            rebuilt_shapes = []
            for b in damped_boxes:
                tb = slide.shapes.add_textbox(b["left"], b["top"], b["width"], b["height"])
                tf = tb.text_frame
                tf.word_wrap = True
                tf.auto_size = MSO_AUTO_SIZE.NONE
                for idx, line_text in enumerate(b["lines"]):
                    p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
                    p.alignment = PP_ALIGN.LEFT
                    p.line_spacing = 1.15 if b["is_title"] else 1.45
                    p.space_after = Pt(12)
                    run = p.add_run()
                    run.text = line_text
                    run.font.size = Pt(b["font_pt"])
                    if self.default_font:
                        run.font.name = self.default_font
                    if b["is_title"]:
                        run.font.bold = True
                rebuilt_textboxes += 1
                rebuilt_shapes.append((tb, b))

            # EP02 Precision Pass across all textboxes on the slide (left flush + vertical equal distribution)
            all_pairs = existing_tb_shapes + rebuilt_shapes
            if all_pairs:
                all_boxes = [dict(b, _idx=i) for i, (_, b) in enumerate(all_pairs)]
                if self.align_left:
                    all_boxes, chg = align_left_flush(all_boxes, slide_w, self.safe_ratio)
                    left_aligned_count += chg
                if self.distribute_v and len(all_boxes) >= 3:
                    all_boxes, mv = distribute_vertically(all_boxes, slide_h, self.safe_ratio)
                    v_distributed_count += mv
                for b in all_boxes:
                    sh = all_pairs[b["_idx"]][0]
                    sh.left, sh.top, sh.width, sh.height = b["left"], b["top"], b["width"], b["height"]

            # Rebind slide to true Blank Slide Layout
            _rebind_slide_to_layout(slide, blank_layout)

        # EP03: Inject 4 real 80% Title Safe Drawing Guides into Slide Master XML
        master_guides = inject_master_safe_guides(prs, self.safe_ratio)
        slide_density_audits: List[Dict[str, Any]] = []
        wcag_contrast_fixes = 0

        palette = THEME_SKINS.get(self.skin) if self.skin else None
        bg_hex = palette["bg"] if palette else "FFFFFF"
        default_fg_hex = palette["fg"] if palette else "111111"

        for slide in prs.slides:
            # EP04: Optional skin background injection + WCAG >= 4.5:1 contrast enforcement on all text runs
            if palette is not None:
                bg_fill = slide.background.fill
                bg_fill.solid()
                bg_fill.fore_color.rgb = RGBColor.from_string(bg_hex)
            if self.enforce_wcag:
                for sh in slide.shapes:
                    if not sh.has_text_frame:
                        continue
                    for para in sh.text_frame.paragraphs:
                        for run in para.runs:
                            cur_hex = None
                            try:
                                if run.font.color is not None and run.font.color.rgb is not None:
                                    cur_hex = str(run.font.color.rgb)
                            except Exception:
                                cur_hex = None
                            target_fg = cur_hex or default_fg_hex
                            safe_hex, healed = enforce_wcag_contrast(target_fg, bg_hex, MIN_WCAG_CONTRAST)
                            if healed or (palette is not None and cur_hex is None):
                                run.font.color.rgb = RGBColor.from_string(safe_hex)
                                if healed:
                                    wcag_contrast_fixes += 1

            slide_boxes_for_audit = [
                {"width": int(sh.width), "height": int(sh.height)}
                for sh in slide.shapes
                if sh.has_text_frame
            ]
            slide_density_audits.append(
                audit_slide_whitespace_and_nodes(
                    slide_boxes_for_audit, slide_w, slide_h, MIN_WHITESPACE_RATIO, MAX_NODES_PER_SLIDE
                )
            )

        dst.parent.mkdir(parents=True, exist_ok=True)
        prs.save(str(dst))
        post_audit = audit_presentation(dst, self.safe_ratio)
        return {
            "output_pptx": str(dst),
            "blank_layout_name": blank_layout.name,
            "purged_placeholders": purged_placeholders,
            "dropped_ghosts": dropped_ghosts,
            "rebuilt_textboxes": rebuilt_textboxes,
            "clamped_boxes": clamped_boxes,
            "damped_moves": damped_moves,
            "left_aligned_count": left_aligned_count,
            "v_distributed_count": v_distributed_count,
            "master_guides_locked": len(master_guides),
            "master_guides": master_guides,
            "wcag_contrast_fixes": wcag_contrast_fixes,
            "skin_applied": self.skin,
            "slide_density_audits": slide_density_audits,
            "post_audit": post_audit,
        }


def build_three_box_macro_deck(
    output_pptx: Path | str,
    title_text: str,
    boxes: List[Dict[str, str]],
    edge_labels: Optional[List[str]] = None,
    skin: str = "swiss_editorial",
    default_font: str = "Microsoft JhengHei",
) -> Dict[str, Any]:
    """EP05: Synthesize a broadcast-safe 16:9 Three-Box Macro Topology .pptx slide (Blank Master + 80% Safe)."""
    dst = Path(output_pptx)
    palette = THEME_SKINS.get(skin, THEME_SKINS["swiss_editorial"])
    prs = Presentation()
    prs.slide_width = Cm(33.867)
    prs.slide_height = Cm(19.05)
    blank_layout = _find_blank_layout(prs)
    guides = inject_master_safe_guides(prs, TITLE_SAFE_RATIO)

    slide = prs.slides.add_slide(blank_layout)
    bg_fill = slide.background.fill
    bg_fill.solid()
    bg_fill.fore_color.rgb = RGBColor.from_string(palette["bg"])

    min_x, min_y, max_x, max_y = safe_zone_bounds(int(prs.slide_width), int(prs.slide_height), TITLE_SAFE_RATIO)
    safe_w = max_x - min_x
    safe_h = max_y - min_y

    # Title TextBox (>= 40pt, flush left inside 80% Title Safe)
    title_h = int(safe_h * 0.16)
    tb_title = slide.shapes.add_textbox(min_x, min_y, safe_w, title_h)
    tf = tb_title.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    p0 = tf.paragraphs[0]
    p0.alignment = PP_ALIGN.LEFT
    r0 = p0.add_run()
    r0.text = title_text
    r0.font.size = Pt(MIN_TITLE_PT)
    r0.font.bold = True
    r0.font.name = default_font
    r0.font.color.rgb = RGBColor.from_string(palette["fg"])

    # Up to 3 macro boxes laid out strictly Left -> Right with orthogonal arrows
    macro_boxes = boxes[:3]
    n_boxes = max(1, len(macro_boxes))
    arrow_w = int(safe_w * 0.06)
    gap_w = int(safe_w * 0.02)
    total_arrows = max(0, n_boxes - 1)
    card_w = (safe_w - total_arrows * (arrow_w + 2 * gap_w)) // n_boxes
    card_top = min_y + title_h + int(safe_h * 0.12)
    card_h = int(safe_h * 0.52)

    labels = edge_labels or ["Flow"] * total_arrows
    for idx, b in enumerate(macro_boxes):
        cx = min_x + idx * (card_w + arrow_w + 2 * gap_w)
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx, card_top, card_w, card_h)
        card.fill.solid()
        card.fill.fore_color.rgb = RGBColor.from_string(palette["structure"])
        card.line.color.rgb = RGBColor.from_string(palette["accent"] if idx == 1 else palette["fg"])
        ctf = card.text_frame
        ctf.word_wrap = True
        ctf.auto_size = MSO_AUTO_SIZE.NONE
        cp1 = ctf.paragraphs[0]
        cp1.alignment = PP_ALIGN.LEFT
        cr1 = cp1.add_run()
        cr1.text = b.get("title", f"Box {idx + 1}")
        cr1.font.size = Pt(24)
        cr1.font.bold = True
        cr1.font.name = default_font
        fg_safe, _ = enforce_wcag_contrast(palette["fg"], palette["structure"], MIN_WCAG_CONTRAST)
        cr1.font.color.rgb = RGBColor.from_string(fg_safe)

        if b.get("body"):
            cp2 = ctf.add_paragraph()
            cp2.alignment = PP_ALIGN.LEFT
            cr2 = cp2.add_run()
            cr2.text = b["body"]
            cr2.font.size = Pt(MIN_BODY_PT)
            cr2.font.name = default_font
            cr2.font.color.rgb = RGBColor.from_string(fg_safe)

        if idx < n_boxes - 1:
            ax = cx + card_w + gap_w
            ay = card_top + card_h // 2 - int(card_h * 0.09)
            ah = int(card_h * 0.18)
            arr = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, ax, ay, arrow_w, ah)
            arr.fill.solid()
            arr.fill.fore_color.rgb = RGBColor.from_string(palette["accent"])
            arr.line.fill.background()
            lbl = str(labels[idx] if idx < len(labels) else "Flow")[:10].strip()
            atb = slide.shapes.add_textbox(ax - gap_w, ay - int(card_h * 0.16), arrow_w + 2 * gap_w, int(card_h * 0.14))
            atf = atb.text_frame
            atf.auto_size = MSO_AUTO_SIZE.NONE
            ap = atf.paragraphs[0]
            ap.alignment = PP_ALIGN.CENTER
            ar = ap.add_run()
            ar.text = lbl
            ar.font.size = Pt(MIN_BODY_PT)
            ar.font.name = default_font
            ar.font.color.rgb = RGBColor.from_string(palette["fg"])

    dst.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(dst))
    post_audit = audit_presentation(dst, TITLE_SAFE_RATIO)
    return {
        "output_pptx": str(dst),
        "skin": skin,
        "macro_box_count": len(macro_boxes),
        "master_guides_locked": len(guides),
        "post_audit": post_audit,
    }


def build_dual_comparison_deck(
    output_pptx: Path | str,
    title_text: str,
    left_baseline: Dict[str, str],
    right_solution: Dict[str, str],
    skin: str = "swiss_editorial",
    default_font: str = "Microsoft JhengHei",
) -> Dict[str, Any]:
    """EP06: Synthesize a symmetric 16:9 Dual-Column Comparison .pptx slide with >=44pt Hero KPI."""
    dst = Path(output_pptx)
    palette = THEME_SKINS.get(skin, THEME_SKINS["swiss_editorial"])
    prs = Presentation()
    prs.slide_width = Cm(33.867)
    prs.slide_height = Cm(19.05)
    blank_layout = _find_blank_layout(prs)
    guides = inject_master_safe_guides(prs, TITLE_SAFE_RATIO)

    slide = prs.slides.add_slide(blank_layout)
    bg_fill = slide.background.fill
    bg_fill.solid()
    bg_fill.fore_color.rgb = RGBColor.from_string(palette["bg"])

    min_x, min_y, max_x, max_y = safe_zone_bounds(int(prs.slide_width), int(prs.slide_height), TITLE_SAFE_RATIO)
    safe_w = max_x - min_x
    safe_h = max_y - min_y

    # Title TextBox (>=40pt)
    title_h = int(safe_h * 0.16)
    tb_title = slide.shapes.add_textbox(min_x, min_y, safe_w, title_h)
    tf = tb_title.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    p0 = tf.paragraphs[0]
    p0.alignment = PP_ALIGN.LEFT
    r0 = p0.add_run()
    r0.text = title_text
    r0.font.size = Pt(MIN_TITLE_PT)
    r0.font.bold = True
    r0.font.name = default_font
    r0.font.color.rgb = RGBColor.from_string(palette["fg"])

    # Pixel-symmetric Left (Baseline) vs Right (Solution with 5% Accent spotlight)
    gap_w = int(safe_w * 0.04)
    card_w = (safe_w - gap_w) // 2
    card_top = min_y + title_h + int(safe_h * 0.08)
    card_h = int(safe_h * 0.72)
    bar_h = int(card_h * 0.04)

    fg_safe, _ = enforce_wcag_contrast(palette["fg"], palette["structure"], MIN_WCAG_CONTRAST)
    accent_safe, _ = enforce_wcag_contrast(palette["accent"], palette["structure"], 3.0)

    for idx, (spec, is_solution) in enumerate(((left_baseline, False), (right_solution, True))):
        cx = min_x + idx * (card_w + gap_w)
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx, card_top, card_w, card_h)
        card.fill.solid()
        card.fill.fore_color.rgb = RGBColor.from_string(palette["structure"])
        card.line.color.rgb = RGBColor.from_string(palette["accent"] if is_solution else palette["fg"])

        # Top color bar (neutral on left, 5% accent on right)
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, cx, card_top, card_w, bar_h)
        bar.fill.solid()
        bar.fill.fore_color.rgb = RGBColor.from_string(palette["accent"] if is_solution else palette["fg"])
        bar.line.fill.background()

        # Heading + Hero KPI (>=44pt) + Sub-label (>=18pt)
        ctf = card.text_frame
        ctf.word_wrap = True
        ctf.auto_size = MSO_AUTO_SIZE.NONE
        p_head = ctf.paragraphs[0]
        p_head.alignment = PP_ALIGN.LEFT
        rh = p_head.add_run()
        rh.text = spec.get("heading", "Solution" if is_solution else "Baseline")
        rh.font.size = Pt(22)
        rh.font.bold = True
        rh.font.name = default_font
        rh.font.color.rgb = RGBColor.from_string(fg_safe)

        p_kpi = ctf.add_paragraph()
        p_kpi.alignment = PP_ALIGN.LEFT
        rk = p_kpi.add_run()
        rk.text = spec.get("kpi", "0.42 us" if is_solution else "> 15 ms")
        rk.font.size = Pt(max(MIN_HERO_KPI_PT, 48.0))
        rk.font.bold = True
        rk.font.name = default_font
        rk.font.color.rgb = RGBColor.from_string(accent_safe if is_solution else fg_safe)

        p_lbl = ctf.add_paragraph()
        p_lbl.alignment = PP_ALIGN.LEFT
        rl = p_lbl.add_run()
        rl.text = spec.get("label", "")
        rl.font.size = Pt(MIN_BODY_PT)
        rl.font.name = default_font
        rl.font.color.rgb = RGBColor.from_string(fg_safe)

    dst.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(dst))
    post_audit = audit_presentation(dst, TITLE_SAFE_RATIO)
    return {
        "output_pptx": str(dst),
        "skin": skin,
        "master_guides_locked": len(guides),
        "card_geometry": {"width": card_w, "height": card_h, "top": card_top, "gap": gap_w},
        "post_audit": post_audit,
    }


def build_fullbleed_cover_deck(
    output_pptx: Path | str,
    image_path: Path | str,
    title_text: str,
    subtitle_text: str = "",
    scrim_copy_opacity: float = 0.82,
    default_font: str = "Microsoft JhengHei",
) -> Dict[str, Any]:
    """EP07: Build a 16:9 full-bleed fill-cropped cover slide with directional gradient scrim & Z-order lock."""
    import io
    from PIL import Image

    src_img_path = Path(image_path)
    if not src_img_path.exists():
        raise PPTXIngressError(f"Cover image not found: {src_img_path}")

    dst = Path(output_pptx)
    prs = Presentation()
    prs.slide_width = Cm(33.867)
    prs.slide_height = Cm(19.05)
    blank_layout = _find_blank_layout(prs)
    guides = inject_master_safe_guides(prs, TITLE_SAFE_RATIO)
    slide = prs.slides.add_slide(blank_layout)

    # 1. Zero-distortion 16:9 Fill-Crop via Pillow
    with Image.open(src_img_path) as im:
        im_rgb = im.convert("RGB")
        crop_box = compute_16x9_fill_crop_box(im_rgb.width, im_rgb.height, 16.0 / 9.0)
        cropped = im_rgb.crop(crop_box).resize((1920, 1080), Image.Resampling.LANCZOS)
        img_buf = io.BytesIO()
        cropped.save(img_buf, format="PNG")
        img_buf.seek(0)

    # 2. Directional linear gradient scrim PNG (left 0..45% dark #060913 -> right 72..100% 0% transparent)
    scrim_w, scrim_h = 320, 180
    scrim = Image.new("RGBA", (scrim_w, scrim_h), (6, 9, 19, 0))
    px = scrim.load()
    max_alpha = int(round(max(0.75, min(0.90, scrim_copy_opacity)) * 255))
    for x in range(scrim_w):
        frac = x / float(scrim_w - 1)
        if frac <= 0.45:
            a = max_alpha
        elif frac >= 0.72:
            a = 0
        else:
            a = int(round(max_alpha * (1.0 - (frac - 0.45) / (0.72 - 0.45))))
        for y in range(scrim_h):
            px[x, y] = (6, 9, 19, a)
    scrim_buf = io.BytesIO()
    scrim.save(scrim_buf, format="PNG")
    scrim_buf.seek(0)

    # 3. Strict Z-Order stack: Bottom=Full-Bleed Image -> Middle=Directional Scrim -> Top=80% Safe TextBox
    slide.shapes.add_picture(img_buf, 0, 0, width=prs.slide_width, height=prs.slide_height)
    slide.shapes.add_picture(scrim_buf, 0, 0, width=prs.slide_width, height=prs.slide_height)

    min_x, min_y, max_x, max_y = safe_zone_bounds(int(prs.slide_width), int(prs.slide_height), TITLE_SAFE_RATIO)
    copy_w = int((max_x - min_x) * 0.52)
    copy_h = int((max_y - min_y) * 0.60)
    copy_top = min_y + int((max_y - min_y) * 0.20)
    tb = slide.shapes.add_textbox(min_x, copy_top, copy_w, copy_h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE

    p1 = tf.paragraphs[0]
    p1.alignment = PP_ALIGN.LEFT
    r1 = p1.add_run()
    r1.text = title_text
    r1.font.size = Pt(max(MIN_HERO_KPI_PT, 46.0))
    r1.font.bold = True
    r1.font.name = default_font
    r1.font.color.rgb = RGBColor.from_string("F8FAFC")

    if subtitle_text:
        p2 = tf.add_paragraph()
        p2.alignment = PP_ALIGN.LEFT
        r2 = p2.add_run()
        r2.text = subtitle_text
        r2.font.size = Pt(max(MIN_BODY_PT, 20.0))
        r2.font.name = default_font
        r2.font.color.rgb = RGBColor.from_string("E2E8F0")

    dst.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(dst))
    post_audit = audit_presentation(dst, TITLE_SAFE_RATIO)
    return {
        "output_pptx": str(dst),
        "crop_box": crop_box,
        "z_order_layers": ["fullbleed_16x9_image", "directional_gradient_scrim", "safe_textbox"],
        "scrim_copy_opacity": scrim_copy_opacity,
        "scrim_subject_opacity": 0.0,
        "master_guides_locked": len(guides),
        "post_audit": post_audit,
    }


def stamp_automotive_compliance_chrome(
    input_pptx: Path | str,
    output_pptx: Path | str,
    req_prefix: str = "REQ-SYS",
    tc_prefix: str = "TC-HIL",
    baseline: str = "v1.0-FROZEN",
    author: str = "Jack Hu",
    reviewer: str = "Independent QA",
    approver: str = "Sovereign",
    asil_level: str = "ASIL-D",
    skin: str = "swiss_editorial",
    default_font: str = "Microsoft JhengHei",
) -> Dict[str, Any]:
    """AUTO09: Stamp ISO 26262 ASIL-D header, RTM trace ID, ASPICE baseline & 3-role sign-off footer onto .pptx."""
    src = Path(input_pptx)
    dst = Path(output_pptx)
    prs = Presentation(str(src))
    palette = THEME_SKINS.get(skin, THEME_SKINS["swiss_editorial"])
    fg_safe, _ = enforce_wcag_contrast(palette["fg"], palette["bg"], MIN_WCAG_CONTRAST)
    slide_w, slide_h = int(prs.slide_width), int(prs.slide_height)
    min_x, min_y, max_x, max_y = safe_zone_bounds(slide_w, slide_h, TITLE_SAFE_RATIO)
    safe_w = max_x - min_x
    band_h = int(slide_h * 0.045)
    hdr_top = max(int(slide_h * 0.04), min_y - band_h)
    ftr_top = min(slide_h - band_h - int(slide_h * 0.03), max_y)
    total = len(prs.slides)

    def _add_stamp(slide, left, top, width, height, text, align):
        tb = slide.shapes.add_textbox(left, top, width, height)
        tf = tb.text_frame
        tf.word_wrap = False
        tf.auto_size = MSO_AUTO_SIZE.NONE
        p = tf.paragraphs[0]
        p.alignment = align
        r = p.add_run()
        r.text = text
        r.font.size = Pt(14)
        r.font.name = default_font
        r.font.color.rgb = RGBColor.from_string(fg_safe)

    for idx, slide in enumerate(prs.slides, start=1):
        req_id = f"{req_prefix}-{idx:03d}"
        tc_id = f"{tc_prefix}-{idx:03d}"
        half_w = safe_w // 2
        _add_stamp(
            slide, min_x, hdr_top, int(safe_w * 0.68), band_h,
            f"[ISO 26262 {asil_level}] | [ASPICE CL3] | Trace: {req_id} -> {tc_id}",
            PP_ALIGN.LEFT,
        )
        _add_stamp(
            slide, min_x + int(safe_w * 0.68), hdr_top, safe_w - int(safe_w * 0.68), band_h,
            f"Baseline: {baseline} | Page {idx:02d} / {total:02d}",
            PP_ALIGN.RIGHT,
        )
        _add_stamp(
            slide, min_x, ftr_top, int(safe_w * 0.58), band_h,
            f"Author: {author} | Reviewer: {reviewer} | Approver: {approver}",
            PP_ALIGN.LEFT,
        )
        _add_stamp(
            slide, min_x + half_w, ftr_top, safe_w - half_w, band_h,
            "ISO 21434 CSMS | SRAM-PUF Verified | ZDR: 0.00 MB",
            PP_ALIGN.RIGHT,
        )

    dst.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(dst))
    return {
        "output_pptx": str(dst),
        "stamped_slides": total,
        "asil_level": asil_level,
        "baseline": baseline,
    }


def inject_linear_motion_path(
    slide,
    shape_id: int,
    dx_frac: float = -0.16,
    duration_sec: float = 4.0,
) -> Dict[str, Any]:
    """EP09: Inject real PowerPoint linear <p:animMotion> path (accel=0, decel=0, withEffect)."""
    dur_ms = max(500, int(round(duration_sec * 1000)))
    sld = slide._element
    for old in list(sld.findall(qn("p:timing"))):
        sld.remove(old)

    timing = etree.SubElement(sld, qn("p:timing"))
    tnLst = etree.SubElement(timing, qn("p:tnLst"))
    par_root = etree.SubElement(tnLst, qn("p:par"))
    cTn_root = etree.SubElement(par_root, qn("p:cTn"), id="1", dur="indefinite", restart="never", nodeType="tmRoot")
    child_root = etree.SubElement(cTn_root, qn("p:childTnLst"))

    seq = etree.SubElement(child_root, qn("p:seq"), concurrent="1", nextAc="seek")
    cTn_seq = etree.SubElement(seq, qn("p:cTn"), id="2", dur="indefinite", nodeType="mainSeq")
    child_seq = etree.SubElement(cTn_seq, qn("p:childTnLst"))

    par_grp = etree.SubElement(child_seq, qn("p:par"))
    cTn_grp = etree.SubElement(par_grp, qn("p:cTn"), id="3", fill="hold")
    st_grp = etree.SubElement(cTn_grp, qn("p:stCondLst"))
    etree.SubElement(st_grp, qn("p:cond"), delay="0")
    child_grp = etree.SubElement(cTn_grp, qn("p:childTnLst"))

    par_eff = etree.SubElement(child_grp, qn("p:par"))
    cTn_eff = etree.SubElement(
        par_eff,
        qn("p:cTn"),
        id="4",
        presetID="0",
        presetClass="path",
        presetSubtype="0",
        fill="hold",
        nodeType="withEffect",
    )
    st_eff = etree.SubElement(cTn_eff, qn("p:stCondLst"))
    etree.SubElement(st_eff, qn("p:cond"), delay="0")
    child_eff = etree.SubElement(cTn_eff, qn("p:childTnLst"))

    path_str = f"M 0 0 L {dx_frac:.4f} 0"
    anim = etree.SubElement(
        child_eff,
        qn("p:animMotion"),
        origin="layout",
        path=path_str,
        pathEditMode="relative",
        rAng="0",
        ptsTypes="",
    )
    cBhvr = etree.SubElement(anim, qn("p:cBhvr"))
    etree.SubElement(cBhvr, qn("p:cTn"), id="5", dur=str(dur_ms), accel="0", decel="0", fill="hold")
    tgtEl = etree.SubElement(cBhvr, qn("p:tgtEl"))
    etree.SubElement(tgtEl, qn("p:spTgt"), spid=str(shape_id))
    attrLst = etree.SubElement(cBhvr, qn("p:attrNameLst"))
    for attr_name in ("ppt_x", "ppt_y"):
        a = etree.SubElement(attrLst, qn("p:attrName"))
        a.text = attr_name

    return {"shape_id": shape_id, "path": path_str, "dur_ms": dur_ms, "accel": 0, "decel": 0}


def build_diagonal_mask_parallax_cover(
    output_pptx: Path | str,
    image_path: Path | str,
    title_text: str,
    subtitle_text: str = "",
    skin: str = "swiss_editorial",
    duration_sec: float = 4.0,
    default_font: str = "Microsoft JhengHei",
) -> Dict[str, Any]:
    """EP09: Build a 16:9 45-deg Diagonal Pill-Grid Cutout Mask + Linear Parallax Motion .pptx Cover."""
    import io
    from PIL import Image, ImageDraw

    src_img_path = Path(image_path)
    if not src_img_path.exists():
        raise PPTXIngressError(f"Background image not found: {src_img_path}")

    palette = THEME_SKINS.get(skin, THEME_SKINS["swiss_editorial"])
    bg_hex = palette["bg"]
    bg_rgb = tuple(int(bg_hex[i:i + 2], 16) for i in (0, 2, 4))
    fg_safe, _ = enforce_wcag_contrast(palette["fg"], bg_hex, MIN_WCAG_CONTRAST)
    accent_hex = palette["accent"]

    dst = Path(output_pptx)
    prs = Presentation()
    prs.slide_width = Cm(33.867)
    prs.slide_height = Cm(19.05)
    blank_layout = _find_blank_layout(prs)
    guides = inject_master_safe_guides(prs, TITLE_SAFE_RATIO)
    slide = prs.slides.add_slide(blank_layout)

    bg_fill = slide.background.fill
    bg_fill.solid()
    bg_fill.fore_color.rgb = RGBColor.from_string(bg_hex)

    # 1. Background image cropped to 120% width (extra 20% rightward slack for linear leftward glide)
    bg_w_px, bg_h_px = 2304, 1080  # 1.2 * 1920 x 1080
    with Image.open(src_img_path) as im:
        im_rgb = im.convert("RGB")
        crop_box = compute_16x9_fill_crop_box(im_rgb.width, im_rgb.height, bg_w_px / float(bg_h_px))
        cropped = im_rgb.crop(crop_box).resize((bg_w_px, bg_h_px), Image.Resampling.LANCZOS)
        bg_buf = io.BytesIO()
        cropped.save(bg_buf, format="PNG")
        bg_buf.seek(0)

    # 2. High-res 45-deg Staggered Rounded-Pill Cutout Mask (left 42% solid copy zone, right 58% diagonal windows)
    mw, mh = 1920, 1080
    alpha = Image.new("L", (mw, mh), 255)
    # Draw pills on an oversized canvas, rotate -45 deg, then composite cutout onto right side
    cut_layer = Image.new("L", (2400, 2400), 0)
    draw = ImageDraw.Draw(cut_layer)
    # 4 staggered diagonal columns of rounded capsules (pill radius = width/2)
    pill_specs = [
        # (x_center, y_start, width, height)
        (1150, 520, 145, 560),
        (1150, 1130, 145, 420),
        (1345, 360, 145, 680),
        (1345, 1090, 145, 520),
        (1540, 480, 145, 620),
        (1540, 1150, 145, 480),
        (1735, 390, 145, 700),
    ]
    for cx, y0, pw, ph in pill_specs:
        x0 = cx - pw // 2
        draw.rounded_rectangle([x0, y0, x0 + pw, y0 + ph], radius=pw // 2, fill=255)

    rotated_cut = cut_layer.rotate(45, resample=Image.Resampling.BICUBIC, expand=False)
    # Crop centered onto 1920x1080 shifted right so left 42% stays 100% solid for typography
    ox, oy = 180, 660
    cut_crop = rotated_cut.crop((ox, oy, ox + mw, oy + mh))
    # Enforce hard left-42% clean typography shield (no cutout leaks into copy zone)
    shield_draw = ImageDraw.Draw(cut_crop)
    shield_draw.rectangle([0, 0, int(mw * 0.43), mh], fill=0)

    # Invert cutout into alpha mask (255 = opaque solid mask, 0 = transparent window)
    alpha_mask = Image.eval(cut_crop, lambda v: max(0, 255 - v))
    mask_img = Image.new("RGBA", (mw, mh), (*bg_rgb, 255))
    mask_img.putalpha(alpha_mask)
    mask_buf = io.BytesIO()
    mask_img.save(mask_buf, format="PNG")
    mask_buf.seek(0)

    # 3. Strict Z-Order Stack:
    #    z=0: 120%-wide Background Image (starts flush-left, right 20% extends for leftward glide)
    #    z=1: 45-deg Pill Cutout Mask PNG (full 16:9)
    #    z=2: 5% Accent vertical bar inside 80% Safe Zone
    #    z=3: Left-40% Title Safe Typography TextBox
    bg_pic = slide.shapes.add_picture(bg_buf, 0, 0, width=int(prs.slide_width * 1.20), height=prs.slide_height)
    bg_pic.name = "!!ParallaxBackdrop"
    mask_pic = slide.shapes.add_picture(mask_buf, 0, 0, width=prs.slide_width, height=prs.slide_height)
    mask_pic.name = "!!DiagonalPillMask"

    motion_meta = inject_linear_motion_path(slide, int(bg_pic.shape_id), dx_frac=-0.16, duration_sec=duration_sec)

    min_x, min_y, max_x, max_y = safe_zone_bounds(int(prs.slide_width), int(prs.slide_height), TITLE_SAFE_RATIO)
    safe_w = max_x - min_x
    safe_h = max_y - min_y

    # Accent vertical bar (5% brand highlight)
    bar_w = int(safe_w * 0.012)
    bar_h = int(safe_h * 0.44)
    bar_top = min_y + int(safe_h * 0.24)
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, min_x, bar_top, bar_w, bar_h)
    bar.fill.solid()
    bar.fill.fore_color.rgb = RGBColor.from_string(accent_hex)
    bar.line.fill.background()

    # Typography TextBox strictly inside left 38% of 80% Safe Zone
    copy_left = min_x + int(safe_w * 0.03)
    copy_w = int(safe_w * 0.38)
    copy_h = int(safe_h * 0.56)
    copy_top = min_y + int(safe_h * 0.22)
    tb = slide.shapes.add_textbox(copy_left, copy_top, copy_w, copy_h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE

    p1 = tf.paragraphs[0]
    p1.alignment = PP_ALIGN.LEFT
    p1.line_spacing = 1.15
    r1 = p1.add_run()
    r1.text = title_text
    r1.font.size = Pt(max(MIN_HERO_KPI_PT, 46.0))
    r1.font.bold = True
    r1.font.name = default_font
    r1.font.color.rgb = RGBColor.from_string(fg_safe)

    if subtitle_text:
        p2 = tf.add_paragraph()
        p2.alignment = PP_ALIGN.LEFT
        p2.space_before = Pt(16)
        p2.line_spacing = 1.4
        r2 = p2.add_run()
        r2.text = subtitle_text
        r2.font.size = Pt(max(MIN_BODY_PT, 20.0))
        r2.font.name = default_font
        r2.font.color.rgb = RGBColor.from_string(fg_safe)

    dst.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(dst))
    post_audit = audit_presentation(dst, TITLE_SAFE_RATIO)
    return {
        "output_pptx": str(dst),
        "skin": skin,
        "z_order_layers": ["parallax_bg_120pct", "diagonal_45deg_pill_cutout_mask", "accent_bar", "left40_safe_typography"],
        "motion_path": motion_meta,
        "master_guides_locked": len(guides),
        "post_audit": post_audit,
    }
