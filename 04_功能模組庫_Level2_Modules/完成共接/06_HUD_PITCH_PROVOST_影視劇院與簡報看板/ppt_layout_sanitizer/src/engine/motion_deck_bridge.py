"""Single-Source Motion Deck & HyperFrames Dual-Output Bridge (PG-MOD-53 v11.0.0).

Absorbed engineering patterns from soil-motion-deck + claude-motion-explainer:
  1. Single-source dual output: one spec generates BOTH Track B (HyperFrames HTML5
     motion project + SRT captions + review-loop timestamps) and Track A (16:9 .pptx
     deck with Sandwich Structure + 8.0x4.5in motion viewport + speaker notes).
  2. Transition-free silent clip windowing (trims overlap with prev/next scenes).
  3. CJK table font charset/pitchFamily XML sanitizer (fixes PowerPoint tofu boxes).
  4. Clause-level narration timing (4.0-4.5 chars/s) & subtitle safe zone (y <= 896px).
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import tempfile
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_AUTO_SIZE
from pptx.util import Inches, Pt

FONT_TAG_RE = re.compile(r"<a:(?:latin|ea|cs|sym)\b[^>]*>")
FONT_HINT_RE = re.compile(r'\s+(?:pitchFamily|charset)="[^"]*"')

DEFAULT_MOTION_THEME: Dict[str, str] = {
    "bg": "#121212",
    "fg": "#F2F0EA",
    "accent": "#FF7A1A",
    "light_bg": "#F7F6F2",
    "light_fg": "#18181B",
    "light_accent": "#E8601A",
    "font_heading": "GenSekiGothic2 TW H",
    "font_body": "GenSekiGothic2 TW M",
}

SUBTITLE_SAFE_MAX_Y_PX = 896  # on 1920x1080 canvas (83.0% height)
MAX_RECOMMENDED_MOTION_SLIDES = 4

_MOTION_HIGH_VALUE_TOKENS = (
    "proof", "flow", "pipeline", "architecture", "kernel", "physics", "geometry",
    "compare", "comparison", "delta", "before", "after", "step", "sequence",
    "timeline", "growth", "transform", "3d", "can", "bus", "zdr", "fsm", "state",
)
_MOTION_LOW_VALUE_TOKENS = (
    "definition", "glossary", "table", "agenda", "appendix", "references", "q&a", "contact",
)


def classify_motion_worthiness(slide: Dict[str, Any]) -> Dict[str, Any]:
    """Score whether a slide justifies motion rendering vs static layout (anti-review-fatigue gate)."""
    role = str(slide.get("role", "content")).lower()
    blob = " ".join(
        [
            str(slide.get("title", "")),
            str(slide.get("narration", "")),
            " ".join(str(b) for b in slide.get("bullets", [])),
        ]
    ).lower()
    if role in ("cover", "cta", "closing", "summary", "agenda"):
        return {"recommended": False, "score": 0, "reason": f"static_role:{role}"}
    pos = sum(1 for tok in _MOTION_HIGH_VALUE_TOKENS if tok in blob)
    neg = sum(1 for tok in _MOTION_LOW_VALUE_TOKENS if tok in blob)
    score = pos - neg
    return {
        "recommended": score >= 1,
        "score": score,
        "reason": "dynamic_process_or_visual" if score >= 1 else "static_text_preferred",
    }


def _hex_to_rgb(hex_color: str) -> RGBColor:
    h = hex_color.lstrip("#")
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def clean_cjk_font_xml(xml: str) -> Tuple[str, int]:
    """Strip optional charset / pitchFamily hints from DrawingML font tags."""
    count = 0

    def _fix(match: re.Match[str]) -> str:
        nonlocal count
        cleaned = FONT_HINT_RE.sub("", match.group(0))
        if cleaned != match.group(0):
            count += 1
        return cleaned

    return FONT_TAG_RE.sub(_fix, xml), count


def strip_cjk_font_charset_hints(
    pptx_path: Path | str,
    check_only: bool = False,
) -> Dict[str, Any]:
    """Audit or strip charset/pitchFamily hints across all ppt/*.xml parts in a .pptx."""
    path = Path(pptx_path)
    changed_parts: Dict[str, int] = {}
    total_tags = 0

    with zipfile.ZipFile(path, "r") as zin:
        items = [(info, zin.read(info.filename)) for info in zin.infolist()]

    rebuilt: List[Tuple[zipfile.ZipInfo, bytes]] = []
    for info, data in items:
        if info.filename.startswith("ppt/") and info.filename.endswith(".xml"):
            xml_text = data.decode("utf-8")
            cleaned, n = clean_cjk_font_xml(xml_text)
            if n:
                changed_parts[info.filename] = n
                total_tags += n
                data = cleaned.encode("utf-8")
        rebuilt.append((info, data))

    if not check_only and total_tags > 0:
        fd, tmp_name = tempfile.mkstemp(suffix=".pptx", dir=str(path.parent))
        os.close(fd)
        try:
            with zipfile.ZipFile(tmp_name, "w", zipfile.ZIP_DEFLATED) as zout:
                for info, data in rebuilt:
                    zout.writestr(info, data)
            os.replace(tmp_name, path)
        except Exception:
            if os.path.exists(tmp_name):
                os.remove(tmp_name)
            raise

    return {
        "pptx": str(path),
        "check_only": check_only,
        "hints_found": total_tags,
        "parts_touched": len(changed_parts),
        "changed_parts": changed_parts,
    }


def _fmt_srt_time(seconds: float) -> str:
    ms_total = max(0, int(round(seconds * 1000.0)))
    hrs, rem = divmod(ms_total, 3_600_000)
    mins, rem = divmod(rem, 60_000)
    secs, ms = divmod(rem, 1000)
    return f"{hrs:02d}:{mins:02d}:{secs:02d},{ms:03d}"


def compute_clause_narration_schedule(
    clauses: Sequence[str],
    chars_per_sec: float = 4.2,
    pause_sec: float = 0.35,
    start_offset: float = 0.0,
) -> Dict[str, Any]:
    """Compute clause-synced timings, SRT entries, and review-loop capture timestamps."""
    if chars_per_sec <= 0:
        raise ValueError("chars_per_sec must be positive")
    cursor = float(start_offset)
    timeline: List[Dict[str, Any]] = []
    srt_lines: List[str] = []
    review_times: List[float] = []

    for idx, raw in enumerate(clauses, start=1):
        text = str(raw).strip()
        if not text:
            continue
        effective_chars = max(4, len(re.sub(r"\s+", "", text)))
        dur = round(max(1.2, effective_chars / chars_per_sec), 2)
        t_start = round(cursor, 2)
        t_end = round(t_start + dur, 2)
        settle_ts = round(max(t_start, t_end - 0.15), 2)
        timeline.append(
            {
                "index": idx,
                "text": text,
                "start": t_start,
                "end": t_end,
                "duration": dur,
                "review_capture_at": settle_ts,
            }
        )
        review_times.append(settle_ts)
        srt_lines.append(f"{idx}\n{_fmt_srt_time(t_start)} --> {_fmt_srt_time(t_end)}\n{text}\n")
        cursor = round(t_end + pause_sec, 2)

    return {
        "total_duration": round(cursor, 2),
        "clause_count": len(timeline),
        "subtitle_safe_max_y_px": SUBTITLE_SAFE_MAX_Y_PX,
        "timeline": timeline,
        "review_timestamps": review_times,
        "srt_text": "\n".join(srt_lines),
    }


def parse_hyperframes_scenes(index_html: str) -> List[Tuple[str, float, float]]:
    """Parse HyperFrames storyboard frame scenes [(frame_id, start, end)] sorted by start."""
    scenes: List[Tuple[str, float, float]] = []
    for m in re.finditer(r"<div\b[^>]*>", index_html):
        tag = m.group(0)
        idm = re.search(r'\bid="el-([^"]+)"', tag)
        src = re.search(r'\bdata-composition-src="([^"]+)"', tag)
        st = re.search(r'\bdata-start="([\d.]+)"', tag)
        du = re.search(r'\bdata-duration="([\d.]+)"', tag)
        if idm and src and st and du and "/frames/" in src.group(1):
            s = float(st.group(1))
            scenes.append((idm.group(1), s, round(s + float(du.group(1)), 4)))
    return sorted(scenes, key=lambda x: x[1])


def compute_silent_clip_windows(
    scenes: Sequence[Tuple[str, float, float]],
) -> Dict[str, Tuple[float, float]]:
    """Trim transition overlaps so each slide clip shows zero neighbor bleed."""
    ordered = sorted(scenes, key=lambda x: x[1])
    windows: Dict[str, Tuple[float, float]] = {}
    for i, (frame, s, e) in enumerate(ordered):
        t0 = max([s] + [pe for _, _, pe in ordered[:i] if pe > s])
        t1 = min([e] + [ns for _, ns, _ in ordered[i + 1 :] if ns < e])
        windows[frame] = (round(t0, 3), round(t1, 3))
    return windows


def cut_silent_clips_ffmpeg(
    video_path: Path | str,
    index_html: str,
    clip_map: Sequence[str],
    out_dir: Path | str,
    default_poster: str = "last",
    crf: int = 20,
) -> List[Dict[str, Any]]:
    """Cut H.264 yuv420p silent clips + poster PNGs for .pptx embedding via ffmpeg."""
    scenes = parse_hyperframes_scenes(index_html)
    if not scenes:
        raise ValueError("No HyperFrames storyboard scenes found in index.html")
    windows = compute_silent_clip_windows(scenes)
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    results: List[Dict[str, Any]] = []

    for pair in clip_map:
        if "=" not in pair:
            raise ValueError(f"Invalid clip_map entry '{pair}', expected NAME=FRAME[@POSTER]")
        name, frame_spec = pair.split("=", 1)
        frame, _, poster = frame_spec.partition("@")
        poster = poster or default_poster
        if frame not in windows:
            raise KeyError(f"Frame '{frame}' not found in index.html scenes: {list(windows)}")
        t0, t1 = windows[frame]
        length = round(t1 - t0, 3)
        if length < 0.5:
            raise ValueError(f"Frame '{frame}' clean window too short ({length}s < 0.5s)")
        mp4 = out / f"{name}.mp4"
        png = out / f"{name}.png"
        subprocess.run(
            [
                "ffmpeg", "-v", "error", "-y",
                "-ss", f"{t0:.3f}", "-to", f"{t1:.3f}",
                "-i", str(video_path), "-an",
                "-c:v", "libx264", "-crf", str(crf), "-preset", "fast",
                "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                str(mp4),
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        if poster == "last":
            seek = ["-sseof", "-0.1"]
        elif poster == "first":
            seek = ["-ss", "0"]
        else:
            at = min(max(float(poster), 0.0), max(length - 0.1, 0.0))
            seek = ["-ss", f"{at:.3f}"]
        subprocess.run(
            [
                "ffmpeg", "-v", "error", "-y",
                *seek, "-i", str(mp4),
                "-frames:v", "1", "-update", "1", str(png),
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        results.append(
            {
                "clip": name,
                "frame": frame,
                "start": t0,
                "end": t1,
                "duration": length,
                "poster": poster,
                "mp4": str(mp4),
                "png": str(png),
            }
        )
    return results


def _render_frame_html(frame_id: str, title: str, bullets: Sequence[str], theme: Dict[str, str]) -> str:
    items = "\n".join(f'      <li class="step">{b}</li>' for b in bullets)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<title>{frame_id}</title>
<style>
  html, body {{ margin: 0; width: 1920px; height: 1080px; background: {theme['bg']}; color: {theme['fg']};
    font-family: "{theme['font_heading']}", sans-serif; overflow: hidden; }}
  .stage {{ position: relative; width: 1720px; height: 796px; margin: 60px auto 0; }}
  h1 {{ font-size: 64px; color: {theme['accent']}; margin: 0 0 36px; }}
  ul {{ font-size: 38px; line-height: 1.55; padding-left: 42px; }}
  .safe-note {{ position: absolute; bottom: 0; right: 0; font-size: 20px; opacity: 0.55; }}
</style>
</head>
<body data-frame="{frame_id}" data-subtitle-safe-max-y="{SUBTITLE_SAFE_MAX_Y_PX}">
  <main class="stage">
    <h1>{title}</h1>
    <ul>
{items}
    </ul>
    <div class="safe-note">PG-MOD-53 Motion Frame :: {frame_id}</div>
  </main>
</body>
</html>
"""


def build_dual_output_motion_package(
    slides_spec: Sequence[Dict[str, Any]],
    out_dir: Path | str,
    deck_filename: str = "dual_output_motion_deck.pptx",
    theme: Optional[Dict[str, str]] = None,
    transition_overlap_sec: float = 0.5,
) -> Dict[str, Any]:
    """Generate BOTH Track B (HyperFrames motion project) and Track A (16:9 .pptx) from one spec."""
    t = dict(DEFAULT_MOTION_THEME)
    if theme:
        t.update(theme)

    root = Path(out_dir)
    frames_dir = root / "compositions" / "frames"
    deck_dir = root / "deck"
    frames_dir.mkdir(parents=True, exist_ok=True)
    deck_dir.mkdir(parents=True, exist_ok=True)

    # 1. Build narration schedule & HyperFrames timeline (Track B)
    all_clauses: List[str] = []
    scene_divs: List[str] = []
    shots_manifest: List[Dict[str, Any]] = []
    cursor = 0.0

    for idx, slide in enumerate(slides_spec, start=1):
        frame_id = str(slide.get("frame") or f"{idx:02d}-slide")
        title = str(slide.get("title", f"Slide {idx}"))
        bullets = [str(b) for b in slide.get("bullets", [])]
        narration = str(slide.get("narration") or title)
        clauses = [c.strip() for c in re.split(r"[,;.\n]+", narration) if c.strip()] or [title]
        all_clauses.extend(clauses)

        sched = compute_clause_narration_schedule(clauses, start_offset=cursor)
        dur = max(3.0, round(sched["total_duration"] - cursor, 2))
        start_at = round(max(0.0, cursor - (transition_overlap_sec if idx > 1 else 0.0)), 2)

        (frames_dir / f"{frame_id}.html").write_text(
            _render_frame_html(frame_id, title, bullets, t),
            encoding="utf-8",
        )
        scene_divs.append(
            f'  <div id="el-{frame_id}" data-composition-src="compositions/frames/{frame_id}.html" '
            f'data-start="{start_at:.2f}" data-duration="{dur:.2f}"></div>'
        )
        shots_manifest.append(
            {
                "slide_index": idx,
                "frame": frame_id,
                "role": slide.get("role", "content"),
                "animate": bool(slide.get("animate", False)),
                "poster": slide.get("poster", "last"),
                "start": start_at,
                "duration": dur,
                "clauses": clauses,
            }
        )
        cursor = round(start_at + dur, 2)

    index_html = (
        "<!DOCTYPE html>\n<html lang=\"en\">\n<head><meta charset=\"utf-8\" />"
        "<title>PG-MOD-53 HyperFrames Timeline</title></head>\n<body>\n"
        + "\n".join(scene_divs)
        + "\n</body>\n</html>\n"
    )
    index_path = root / "index.html"
    index_path.write_text(index_html, encoding="utf-8")

    global_sched = compute_clause_narration_schedule(all_clauses)
    (root / "theme.json").write_text(json.dumps(t, indent=2), encoding="utf-8")
    (root / "shots.json").write_text(json.dumps(shots_manifest, indent=2), encoding="utf-8")
    (root / "captions.srt").write_text(global_sched["srt_text"], encoding="utf-8")
    (root / "review_timestamps.json").write_text(
        json.dumps(global_sched["review_timestamps"], indent=2),
        encoding="utf-8",
    )

    clip_windows = compute_silent_clip_windows(parse_hyperframes_scenes(index_html))

    # 2. Build Track A: 16:9 Widescreen .pptx with Sandwich Structure + 8.0x4.5in Motion Viewport
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    animated_slides: List[Dict[str, Any]] = []
    for idx, (slide, shot) in enumerate(zip(slides_spec, shots_manifest), start=1):
        s = prs.slides.add_slide(blank)
        role = str(slide.get("role", "content")).lower()
        is_dark = role in ("cover", "cta", "closing", "summary")
        bg_hex = t["bg"] if is_dark else t["light_bg"]
        fg_hex = t["fg"] if is_dark else t["light_fg"]
        acc_hex = t["accent"] if is_dark else t["light_accent"]

        fill = s.background.fill
        fill.solid()
        fill.fore_color.rgb = _hex_to_rgb(bg_hex)

        title_box = s.shapes.add_textbox(Inches(0.6), Inches(0.45), Inches(12.1), Inches(1.0))
        tf = title_box.text_frame
        tf.word_wrap = True
        tf.auto_size = MSO_AUTO_SIZE.NONE
        p0 = tf.paragraphs[0]
        r0 = p0.add_run()
        r0.text = str(slide.get("title", f"Slide {idx}"))
        r0.font.size = Pt(40)
        r0.font.bold = True
        r0.font.color.rgb = _hex_to_rgb(acc_hex if is_dark else fg_hex)

        bullets = [str(b) for b in slide.get("bullets", [])]
        if shot["animate"]:
            # Left 8.0 x 4.5 in (16:9) dark motion viewport + Right 3.9 in summary column
            vp = s.shapes.add_textbox(Inches(0.6), Inches(1.85), Inches(8.0), Inches(4.5))
            vp.fill.solid()
            vp.fill.fore_color.rgb = _hex_to_rgb(t["bg"])
            vtf = vp.text_frame
            vtf.word_wrap = True
            vtf.auto_size = MSO_AUTO_SIZE.NONE
            vp0 = vtf.paragraphs[0]
            vr0 = vp0.add_run()
            w_t0, w_t1 = clip_windows[shot["frame"]]
            clip_len = round(w_t1 - w_t0, 2)
            vr0.text = f"[MOTION VIEWPORT 16:9] p{idx:02d} <- {shot['frame']} ({clip_len:.2f}s)"
            vr0.font.size = Pt(20)
            vr0.font.bold = True
            vr0.font.color.rgb = _hex_to_rgb(t["accent"])

            side = s.shapes.add_textbox(Inches(8.9), Inches(1.85), Inches(3.85), Inches(4.5))
            stf = side.text_frame
            stf.word_wrap = True
            stf.auto_size = MSO_AUTO_SIZE.NONE
            for bi, btxt in enumerate(bullets or ["Key visual takeaway"]):
                bp = stf.paragraphs[0] if bi == 0 else stf.add_paragraph()
                bp.space_after = Pt(12)
                br = bp.add_run()
                br.text = f"- {btxt}"
                br.font.size = Pt(18)
                br.font.color.rgb = _hex_to_rgb(fg_hex)

            animated_slides.append(
                {
                    "slide": idx,
                    "clip": f"p{idx:02d}",
                    "frame": shot["frame"],
                    "clean_window": [w_t0, w_t1],
                    "duration": clip_len,
                    "poster": shot["poster"],
                }
            )
            notes = s.notes_slide.notes_text_frame
            clause_sched = compute_clause_narration_schedule(shot["clauses"], start_offset=0.0)
            pause_cues = ", ".join(f"t={ts:.2f}s" for ts in clause_sched["review_timestamps"])
            notes.text = (
                f"MOTION CLIP p{idx:02d} ({shot['frame']}): {clip_len:.2f}s "
                f"[window {w_t0:.2f}s..{w_t1:.2f}s, poster={shot['poster']}]\n"
                f"PAUSE CUES (mute playback + laser pointer): {pause_cues}"
            )
        else:
            body = s.shapes.add_textbox(Inches(0.6), Inches(1.85), Inches(12.1), Inches(4.8))
            btf = body.text_frame
            btf.word_wrap = True
            btf.auto_size = MSO_AUTO_SIZE.NONE
            for bi, btxt in enumerate(bullets or [str(slide.get("narration", ""))]):
                bp = btf.paragraphs[0] if bi == 0 else btf.add_paragraph()
                bp.space_after = Pt(12)
                br = bp.add_run()
                br.text = f"- {btxt}"
                br.font.size = Pt(20)
                br.font.color.rgb = _hex_to_rgb(fg_hex)

    pptx_path = deck_dir / deck_filename
    prs.save(str(pptx_path))
    cjk_fix = strip_cjk_font_charset_hints(pptx_path, check_only=False)
    cjk_check = strip_cjk_font_charset_hints(pptx_path, check_only=True)

    motion_audit = [
        {"slide": i, "animate": bool(sl.get("animate", False)), **classify_motion_worthiness(sl)}
        for i, sl in enumerate(slides_spec, start=1)
    ]
    return {
        "version": "11.1.0-MOTION-DUAL-OUTPUT",
        "track_a_pptx": str(pptx_path),
        "track_b_index_html": str(index_path),
        "track_b_srt": str(root / "captions.srt"),
        "track_b_review_timestamps": global_sched["review_timestamps"],
        "slide_count": len(slides_spec),
        "animated_slides": animated_slides,
        "motion_worthiness_audit": motion_audit,
        "motion_cap_ok": len(animated_slides) <= MAX_RECOMMENDED_MOTION_SLIDES,
        "cjk_font_fix": cjk_fix,
        "cjk_font_check_remaining": cjk_check["hints_found"],
        "subtitle_safe_max_y_px": SUBTITLE_SAFE_MAX_Y_PX,
    }
