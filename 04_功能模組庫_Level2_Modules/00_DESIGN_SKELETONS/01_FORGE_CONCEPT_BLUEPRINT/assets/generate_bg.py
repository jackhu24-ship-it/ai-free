"""
PHANToM Grid :: Blueprint Grid Background Asset Generator
Generates high-precision technical drafting parchment background (1440 x 2560 px).
"""
import os
import math
from PIL import Image, ImageDraw

def generate_blueprint_background(output_path: str, width: int = 1440, height: int = 2560):
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    
    # 60% Base parchment color: #EBEEF2
    bg_color = (235, 238, 242, 255)
    img = Image.new("RGBA", (width, height), bg_color)
    draw = ImageDraw.Draw(img)
    
    # Grid colors
    minor_grid_color = (226, 231, 237, 200)   # #E2E7ED
    major_grid_color = (212, 219, 228, 240)   # #D4DBE4
    axis_color = (195, 205, 218, 255)         # #C3CDDA
    crosshair_color = (175, 187, 202, 255)    # #AFBBCA
    border_color = (160, 172, 188, 255)       # #A0ACBC
    
    # 1. Minor grid (every 20px)
    for x in range(0, width, 20):
        draw.line([(x, 0), (x, height)], fill=minor_grid_color, width=1)
    for y in range(0, height, 20):
        draw.line([(0, y), (width, y)], fill=minor_grid_color, width=1)
        
    # 2. Major grid (every 100px)
    for x in range(0, width, 100):
        draw.line([(x, 0), (x, height)], fill=major_grid_color, width=1)
    for y in range(0, height, 100):
        draw.line([(0, y), (width, y)], fill=major_grid_color, width=1)
        
    # 3. Framing Border (Margin 48px)
    margin = 48
    draw.rectangle([margin, margin, width - margin, height - margin], outline=border_color, width=2)
    # Inner subtle double stroke
    draw.rectangle([margin + 4, margin + 4, width - margin - 4, height - margin - 4], outline=minor_grid_color, width=1)
    
    # Corner brackets (4 corners)
    bracket_len = 32
    # Top-Left
    draw.line([(margin - 8, margin), (margin + bracket_len, margin)], fill=axis_color, width=2)
    draw.line([(margin, margin - 8), (margin, margin + bracket_len)], fill=axis_color, width=2)
    # Top-Right
    draw.line([(width - margin - bracket_len, margin), (width - margin + 8, margin)], fill=axis_color, width=2)
    draw.line([(width - margin, margin - 8), (width - margin, margin + bracket_len)], fill=axis_color, width=2)
    # Bottom-Left
    draw.line([(margin - 8, height - margin), (margin + bracket_len, height - margin)], fill=axis_color, width=2)
    draw.line([(margin, height - margin - bracket_len), (margin, height - margin + 8)], fill=axis_color, width=2)
    # Bottom-Right
    draw.line([(width - margin - bracket_len, height - margin), (width - margin + 8, height - margin)], fill=axis_color, width=2)
    draw.line([(width - margin, height - margin - bracket_len), (width - margin, height - margin + 8)], fill=axis_color, width=2)

    # 4. Perimeter Millimeter Tick Marks
    # Horizontal ticks (top and bottom border)
    for x in range(margin, width - margin + 1, 10):
        tick_h = 6 if (x - margin) % 50 == 0 else (10 if (x - margin) % 100 == 0 else 3)
        draw.line([(x, margin), (x, margin + tick_h)], fill=axis_color, width=1)
        draw.line([(x, height - margin - tick_h), (x, height - margin)], fill=axis_color, width=1)
        
    # Vertical ticks (left and right border)
    for y in range(margin, height - margin + 1, 10):
        tick_w = 6 if (y - margin) % 50 == 0 else (10 if (y - margin) % 100 == 0 else 3)
        draw.line([(margin, y), (margin + tick_w, y)], fill=axis_color, width=1)
        draw.line([(width - margin - tick_w, y), (width - margin, y)], fill=axis_color, width=1)

    # 5. Strategic Crosshair Targets (Key layout intersection nodes)
    crosshair_points = [
        (48, 240), (width - 48, 240),
        (420, 240), (420, 1435),
        (48, 1240), (768, 1240), (width - 48, 1240),
        (48, 2010), (width - 48, 2010),
        (width // 2, margin), (width // 2, height - margin),
        (margin, height // 2), (width - margin, height // 2)
    ]
    
    for (cx, cy) in crosshair_points:
        radius = 8
        # Circle
        draw.ellipse([cx - radius, cy - radius, cx + radius, cy + radius], outline=crosshair_color, width=1)
        # Crosshair lines
        draw.line([(cx - radius - 5, cy), (cx + radius + 5, cy)], fill=crosshair_color, width=1)
        draw.line([(cx, cy - radius - 5), (cx, cy + radius + 5)], fill=crosshair_color, width=1)
        
    # 6. Save image
    img.save(output_path, "PNG", optimize=True)
    size_bytes = os.path.getsize(output_path)
    print(f"[OK] Generated Blueprint Grid Background: {output_path} ({width}x{height}, {size_bytes} bytes)")

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(__file__), "blueprint_grid_bg.png")
    generate_blueprint_background(out)
