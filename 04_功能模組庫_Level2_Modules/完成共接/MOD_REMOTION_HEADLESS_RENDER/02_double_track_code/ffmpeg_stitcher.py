# -*- coding: utf-8 -*-
"""
PHANToM Grid :: MOD_REMOTION_HEADLESS_RENDER_V3_SS
ffmpeg_stitcher.py -- real PNG sequence -> H.264 MP4, verified by ffprobe.

Also measures integrated loudness (EBU R128) on real audio input when one
is supplied. Nothing is synthesised to fake a loudness reading.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any, Dict, Optional

LUFS_RE = re.compile(r"I:\s*(-?\d+(?:\.\d+)?)\s*LUFS")


class StitchError(RuntimeError):
    pass


def _which(tool: str) -> str:
    found = shutil.which(tool)
    if not found:
        raise StitchError(f"{tool} not found on PATH")
    return found


def stitch_frames(
    frames_dir: Path,
    out_mp4: Path,
    fps: int = 30,
    start_number: int = 1,
    codec: str = "libx264",
    pixel_format: str = "yuv420p",
    crf: int = 20,
    timeout_sec: int = 600,
) -> Dict[str, Any]:
    ffmpeg = _which("ffmpeg")
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    if out_mp4.exists():
        out_mp4.unlink()

    pattern = str(frames_dir / "frame_%04d.png")
    cmd = [
        ffmpeg,
        "-y",
        "-hide_banner",
        "-loglevel", "error",
        "-framerate", str(int(fps)),
        "-start_number", str(int(start_number)),
        "-i", pattern,
        "-c:v", codec,
        "-pix_fmt", pixel_format,
        "-crf", str(int(crf)),
        "-movflags", "+faststart",
        str(out_mp4),
    ]
    proc = subprocess.run(cmd, capture_output=True, timeout=timeout_sec, check=False)
    if proc.returncode != 0 or not out_mp4.is_file():
        tail = (proc.stderr or b"").decode("utf-8", "ignore")[-1200:]
        raise StitchError(f"ffmpeg failed (rc={proc.returncode}): {tail}")

    probe = probe_video(out_mp4)
    return {
        "path": str(out_mp4.resolve()),
        "size_bytes": out_mp4.stat().st_size,
        "fps": int(fps),
        "probe": probe,
    }


def probe_video(path: Path, timeout_sec: int = 120) -> Dict[str, Any]:
    ffprobe = _which("ffprobe")
    cmd = [
        ffprobe,
        "-v", "error",
        "-select_streams", "v:0",
        "-count_frames",
        "-show_entries", "stream=width,height,nb_read_frames,r_frame_rate,codec_name,pix_fmt,duration",
        "-of", "json",
        str(path),
    ]
    proc = subprocess.run(cmd, capture_output=True, timeout=timeout_sec, check=False)
    if proc.returncode != 0:
        tail = (proc.stderr or b"").decode("utf-8", "ignore")[-800:]
        raise StitchError(f"ffprobe failed (rc={proc.returncode}): {tail}")
    payload = json.loads((proc.stdout or b"{}").decode("utf-8", "ignore") or "{}")
    streams = payload.get("streams") or [{}]
    stream = streams[0]
    return {
        "codec_name": stream.get("codec_name"),
        "pix_fmt": stream.get("pix_fmt"),
        "width": int(stream.get("width", 0) or 0),
        "height": int(stream.get("height", 0) or 0),
        "nb_read_frames": int(stream.get("nb_read_frames", 0) or 0),
        "r_frame_rate": stream.get("r_frame_rate"),
        "duration": stream.get("duration"),
    }


def measure_lufs(audio_path: Path, timeout_sec: int = 180) -> Optional[float]:
    """Measure integrated loudness of a real audio file (EBU R128)."""
    ffmpeg = _which("ffmpeg")
    cmd = [
        ffmpeg,
        "-hide_banner",
        "-nostats",
        "-i", str(audio_path),
        "-af", "ebur128=framelog=verbose",
        "-f", "null", "-",
    ]
    proc = subprocess.run(cmd, capture_output=True, timeout=timeout_sec, check=False)
    text = (proc.stderr or b"").decode("utf-8", "ignore")
    matches = LUFS_RE.findall(text)
    if not matches:
        return None
    return float(matches[-1])
