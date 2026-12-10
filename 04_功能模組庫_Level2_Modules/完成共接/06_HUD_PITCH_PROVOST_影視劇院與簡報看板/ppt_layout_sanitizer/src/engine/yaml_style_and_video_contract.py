"""YAML 3-Layer Design Contract & HyperFrames Hybrid AI-Video Linter (PG-MOD-53 v12.0.0).

Deep-water engineering absorbed & upgraded from:
  - yaml-image-deck & NotebookLM YAML Visual DNA (Style -> Layout -> Content -> Output)
  - claude-motion-explainer-video (ai-video.md HyperFrames <video> hard rules)
  - open-slide (@slide-comment pin-to-source edit loop on 1920x1080 canvas)
"""
from __future__ import annotations

import re
from typing import Any, Dict, List, Sequence

import yaml

from src.kernels.pptx_hygiene_kernel import wcag_contrast_ratio

MAX_PARALLEL_SUBAGENTS = 6
MAX_AI_VIDEO_CLIPS_PER_EXPLAINER = 4
VALID_OUTPUT_MODES = ("plate", "baked")

_VIDEO_TAG_RE = re.compile(r"<video\b[^>]*>", re.I)
_TIMED_WRAPPER_VIDEO_RE = re.compile(
    r"<div\b[^>]*\bdata-(?:start|duration)=[^>]*>(?:(?!</div).)*?<video\b",
    re.I | re.S,
)
_SLIDE_COMMENT_RE = re.compile(r"@slide-comment\s*\(([^)]+)\)\s*:\s*(.+)")


def validate_yaml_design_contract(yaml_text: str) -> Dict[str, Any]:
    """Validate a 3-layer YAML Design Contract (Style -> Layout -> Content -> Output).

    Enforces:
      - WCAG >= 4.5:1 foreground/background contrast
      - Heading >= 40pt, body >= 18pt
      - Output mode in {'plate', 'baked'}
      - Parallel subagent fan-out <= 6
    """
    data = yaml.safe_load(yaml_text)
    if not isinstance(data, dict):
        raise ValueError("YAML Design Contract must be a mapping")

    errors: List[str] = []
    style = data.get("style") or {}
    layout = data.get("layout") or {}
    execution = data.get("execution") or {}

    bg = str(style.get("bg", "#121212")).lstrip("#")
    fg = str(style.get("fg", "#F2F0EA")).lstrip("#")
    contrast = round(wcag_contrast_ratio(fg, bg), 2)
    if contrast < 4.5:
        errors.append(f"WCAG contrast {contrast}:1 < 4.5:1 ({fg} on {bg})")

    heading_pt = float(style.get("heading_pt", 40.0))
    body_pt = float(style.get("body_pt", 18.0))
    if heading_pt < 40.0:
        errors.append(f"heading_pt {heading_pt} < 40.0")
    if body_pt < 18.0:
        errors.append(f"body_pt {body_pt} < 18.0")

    mode = str(layout.get("output_mode", "plate")).lower()
    if mode not in VALID_OUTPUT_MODES:
        errors.append(f"Invalid output_mode '{mode}', must be one of {VALID_OUTPUT_MODES}")

    workers = int(execution.get("parallel_subagents", 1))
    if workers < 1 or workers > MAX_PARALLEL_SUBAGENTS:
        errors.append(f"parallel_subagents {workers} out of bounds [1..{MAX_PARALLEL_SUBAGENTS}]")

    return {
        "valid": len(errors) == 0,
        "contrast_ratio": contrast,
        "output_mode": mode,
        "parallel_subagents": workers,
        "errors": errors,
    }


def lint_hyperframes_video_layer(html_text: str) -> Dict[str, Any]:
    """Enforce HyperFrames AI-video placement hard rules (ai-video.md).

    Rules:
      1. media_missing_id: every <video> MUST have an `id` (else freezes on frame 1).
      2. video_missing_muted: every <video> MUST be `muted` (narration owns audio).
      3. video_missing_timing: every <video> MUST declare `data-start` and `data-duration`.
      4. video_nested_in_timed_element: <video> MUST NOT be inside a timed parent div.
      5. clip_budget_exceeded: max 4 AI video clips per explainer.
    """
    errors: List[str] = []
    tags = _VIDEO_TAG_RE.findall(html_text)
    for idx, tag in enumerate(tags, start=1):
        if not re.search(r'\bid="[^"]+"', tag):
            errors.append(f"media_missing_id: video #{idx}")
        if not re.search(r"\bmuted\b", tag, re.I):
            errors.append(f"video_missing_muted: video #{idx}")
        if not (re.search(r'\bdata-start="[\d.]+"', tag) and re.search(r'\bdata-duration="[\d.]+"', tag)):
            errors.append(f"video_missing_timing: video #{idx}")

    if _TIMED_WRAPPER_VIDEO_RE.search(html_text):
        errors.append("video_nested_in_timed_element: <video> must be sibling, not child, of timed div")

    if len(tags) > MAX_AI_VIDEO_CLIPS_PER_EXPLAINER:
        errors.append(f"clip_budget_exceeded: {len(tags)} > {MAX_AI_VIDEO_CLIPS_PER_EXPLAINER}")

    return {
        "passed": len(errors) == 0,
        "video_count": len(tags),
        "errors": errors,
    }


def extract_slide_comments(source_text: str) -> List[Dict[str, str]]:
    """Parse open-slide style `@slide-comment(target): instruction` markers for agent edit loops."""
    out: List[Dict[str, str]] = []
    for target, note in _SLIDE_COMMENT_RE.findall(source_text):
        out.append({"target": target.strip(), "instruction": note.strip()})
    return out
