# -*- coding: utf-8 -*-
"""
PHANToM GRID :: PG-MOD-OMNI-HAND (05_Headless_L3_CLI)
FFmpeg 60FPS / 1440P 無頭轉碼管道
"""
from typing import Dict, Any
from .subproc_sanitizer import SubprocSanitizer

class FFmpegHeadlessPipeline:
    def __init__(self, ffmpeg_bin: str = "ffmpeg"):
        self.ffmpeg_bin = ffmpeg_bin

    def transcode_video_1440p(self, input_path: str, output_path: str, mock_mode: bool = True) -> Dict[str, Any]:
        """封裝 1440P/60FPS 標準無頭轉碼指令"""
        cmd = [
            self.ffmpeg_bin,
            "-y",
            "-i", input_path,
            "-vf", "scale=2560:1440",
            "-r", "60",
            "-c:v", "libx264",
            "-pix_fmt", "yuv420p",
            output_path
        ]
        return SubprocSanitizer.run_safe_process(cmd, timeout_sec=30.0, mock_mode=mock_mode)
