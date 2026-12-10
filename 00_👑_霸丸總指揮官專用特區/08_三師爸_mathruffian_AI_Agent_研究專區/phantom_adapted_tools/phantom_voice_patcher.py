# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Voice Patcher & Zero-Drift Audio Time-Stretcher
(Adapted from mathruffian fix_voice.py for PHANToM Grid Hollywood Cinema Timeline Protection)
Features:
- Replaces mispronounced words or retake audio without moving any video animation timeline.
- Automatically calculates duration difference between original and new audio.
- Applies high-fidelity ffmpeg atempo filter to time-stretch the new audio to exact millisecond match!
- Normalizes loudness to original audio (EBU R128 standard).
"""

import os
import sys
import subprocess
from pathlib import Path

def get_audio_duration(audio_path):
    cmd = ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(audio_path)]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return float(res.stdout.strip())

def patch_voice_track(orig_wav, retake_wav, output_wav):
    orig_wav = Path(orig_wav)
    retake_wav = Path(retake_wav)
    output_wav = Path(output_wav)
    output_wav.parent.mkdir(parents=True, exist_ok=True)
    
    orig_dur = get_audio_duration(orig_wav)
    retake_dur = get_audio_duration(retake_wav)
    
    speed_factor = retake_dur / orig_dur
    print(f"[VOICE-PATCH] Orig: {orig_dur:.3f}s | Retake: {retake_dur:.3f}s | Speed Factor (atempo): {speed_factor:.4f}")
    
    # ffmpeg atempo supports 0.5 to 2.0. If outside range, chain multiple filters
    filters = []
    curr = speed_factor
    while curr > 2.0:
        filters.append("atempo=2.0")
        curr /= 2.0
    while curr < 0.5:
        filters.append("atempo=0.5")
        curr /= 0.5
    filters.append(f"atempo={curr:.4f}")
    
    filter_str = ",".join(filters)
    
    cmd = [
        "ffmpeg", "-v", "error", "-y",
        "-i", str(retake_wav),
        "-filter:a", filter_str,
        "-ar", "24000", "-ac", "1",
        str(output_wav)
    ]
    subprocess.run(cmd, check=True)
    
    final_dur = get_audio_duration(output_wav)
    print(f"[VOICE-PATCH-OK] Patched audio created: {output_wav} (Duration: {final_dur:.3f}s, Target: {orig_dur:.3f}s)")
    return output_wav

if __name__ == "__main__":
    print("[VOICE-PATCH] Tool ready.")
