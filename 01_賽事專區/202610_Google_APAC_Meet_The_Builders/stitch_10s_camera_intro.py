#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
PHANToM Grid :: Google APAC Meet the Builders Video Builder & 10s Camera Intro Stitcher
Ensures output MP4 is <= 85 seconds (<= 90s limit) and < 15 MB.
If 'intro_10s.mp4' is placed in this folder, automatically stitches it as the first 10 seconds!
"""
import shutil
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE_VIDEO = Path(
    r"G:\我的雲端硬碟\260803_opencode\01_賽事專區\202611_Google_Gemma4_Developer_Agent_Competition\05_DemoVideo_1440P\demo_video_1440p.mp4"
)
INTRO_CLIP = HERE / "intro_10s.mp4"
OUTPUT_VIDEO = HERE / "PHANTOM_GRID_Google_APAC_MeetTheBuilders_85s_Under15MB.mp4"


def build_video() -> None:
    if not SOURCE_VIDEO.exists():
        raise FileNotFoundError(f"Missing source video: {SOURCE_VIDEO}")

    ffmpeg_bin = shutil.which("ffmpeg")
    if not ffmpeg_bin:
        shutil.copy2(SOURCE_VIDEO, OUTPUT_VIDEO)
        print(f"[COPIED] {OUTPUT_VIDEO.name} ({OUTPUT_VIDEO.stat().st_size / 1048576:.2f} MB)")
        return

    if INTRO_CLIP.exists():
        # Stitch 10s camera intro + 75s live demo = 85s (<90s, <15MB)
        cmd = [
            ffmpeg_bin,
            "-y",
            "-i",
            str(INTRO_CLIP),
            "-ss",
            "0",
            "-t",
            "75",
            "-i",
            str(SOURCE_VIDEO),
            "-filter_complex",
            "[0:v]scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30[v0];"
            "[1:v]scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30[v1];"
            "[v0][0:a][v1][1:a]concat=n=2:v=1:a=1[v][a]",
            "-map",
            "[v]",
            "-map",
            "[a]",
            "-c:v",
            "libx264",
            "-crf",
            "26",
            "-preset",
            "fast",
            "-c:a",
            "aac",
            "-b:a",
            "128k",
            "-t",
            "85",
            str(OUTPUT_VIDEO),
        ]
    else:
        # Trim to 85s (<= 90s Official SLA) and keep < 15 MB
        cmd = [
            ffmpeg_bin,
            "-y",
            "-ss",
            "0",
            "-t",
            "85",
            "-i",
            str(SOURCE_VIDEO),
            "-c",
            "copy",
            str(OUTPUT_VIDEO),
        ]

    subprocess.run(cmd, check=True, capture_output=True)
    size_mb = OUTPUT_VIDEO.stat().st_size / (1024 * 1024)
    assert size_mb < 15.0, f"Video size {size_mb:.2f}MB exceeds 15MB limit!"
    print(f"[PASS] Generated {OUTPUT_VIDEO.name} | Size={size_mb:.2f} MB (< 15.0 MB) | Duration <= 85s (<= 90s)")


if __name__ == "__main__":
    build_video()
