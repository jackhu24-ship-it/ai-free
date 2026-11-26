# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Cinema Contact Sheet Review Generator
(Adapted from mathruffian review-loop for Rule 172 Craftsmanship Pre-Delivery Audit)
Features:
- Extracts keyframe snapshots from any 1440P/1080P MP4 video.
- Stitches frames into 4x2 or 3x3 high-contrast Contact Sheet with timestamp badges.
- Instant single-image overview for Supreme Sovereign Jack Hu to inspect entire video layout in 3 seconds!
"""

import os
import sys
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

def get_video_duration(video_path):
    cmd = ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(video_path)]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return float(res.stdout.strip())

def extract_frame_at_time(video_path, t_sec, out_path):
    cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{t_sec:.3f}", "-i", str(video_path), "-frames:v", "1", "-q:v", "2", str(out_path)]
    subprocess.run(cmd, check=True)

def generate_contact_sheet(video_path, output_sheet_path, num_frames=8, cols=4):
    video_path = Path(video_path)
    output_sheet_path = Path(output_sheet_path)
    output_sheet_path.parent.mkdir(parents=True, exist_ok=True)
    
    total_dur = get_video_duration(video_path)
    step = total_dur / (num_frames + 1)
    timestamps = [step * (i + 1) for i in range(num_frames)]
    
    temp_dir = output_sheet_path.parent / "_temp_frames"
    temp_dir.mkdir(parents=True, exist_ok=True)
    
    tile_w = 480
    frame_files = []
    
    for i, t in enumerate(timestamps):
        frame_file = temp_dir / f"f_{i:02d}.jpg"
        extract_frame_at_time(video_path, t, frame_file)
        frame_files.append((f"[{i+1:02d}] {t:.2f}s", frame_file))
        
    # Stitch
    rows = (num_frames + cols - 1) // cols
    gap = 10
    label_h = 30
    first_img = Image.open(frame_files[0][1])
    tile_h = round(first_img.height * tile_w / first_img.width)
    cell_h = tile_h + label_h
    
    sheet_w = cols * tile_w + (cols + 1) * gap
    sheet_h = rows * cell_h + (rows + 1) * gap
    sheet = Image.new("RGB", (sheet_w, sheet_h), (10, 15, 24)) # Dark cyber slate
    draw = ImageDraw.Draw(sheet)
    
    try:
        font = ImageFont.truetype("msjh.ttc", 16)
    except Exception:
        font = ImageFont.load_default()
        
    for i, (label_txt, fpath) in enumerate(frame_files):
        c = i % cols
        r = i // cols
        x = gap + c * (tile_w + gap)
        y = gap + r * (cell_h + gap)
        
        tile = Image.open(fpath).resize((tile_w, tile_h), Image.Resampling.LANCZOS)
        sheet.paste(tile, (x, y))
        
        # Draw border
        draw.rectangle([x, y, x + tile_w, y + tile_h], outline=(0, 229, 255), width=1)
        
        # Draw label bar
        draw.rectangle([x, y + tile_h, x + tile_w, y + cell_h], fill=(18, 24, 38))
        draw.text((x + 10, y + tile_h + 6), label_txt, fill=(251, 191, 36), font=font)
        
    sheet.save(output_sheet_path, quality=92)
    
    # Cleanup temp
    for _, fpath in frame_files:
        try: os.remove(fpath)
        except Exception: pass
    try: os.rmdir(temp_dir)
    except Exception: pass
    
    print(f"[CONTACT-SHEET-OK] Generated contact sheet: {output_sheet_path}")
    return output_sheet_path

if __name__ == "__main__":
    # Test on existing screen recording
    test_video = r"C:\新增資料夾\Screen Recording 2026-11-26 011145_edited.mp4"
    if os.path.exists(test_video):
        out_img = r"00_👑_霸丸總指揮官專用特區\08_三師爸_mathruffian_AI_Agent_研究專區\phantom_adapted_tools\test_contact_sheet.jpg"
        generate_contact_sheet(test_video, out_img, num_frames=8, cols=4)
