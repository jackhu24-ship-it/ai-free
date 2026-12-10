"""
PHANToM Grid :: Render 1:1 High-Res Cover Preview (Dark Theme) matching user screenshot
"""
import os
from PIL import Image, ImageDraw, ImageFont

def render_dark_cover(output_path: str):
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    width, height = 1920, 1080
    bg_color = (22, 25, 30) # #16191E
    img = Image.new("RGB", (width, height), bg_color)
    draw = ImageDraw.Draw(img)
    
    # Left Margin
    x = 120
    y = 380
    
    # 1. Category Tag: CONCEPT ART SHEET // 概念設計圖鑑骨架
    # Orange: (224, 106, 38)
    draw.text((x, y), "CONCEPT  ART  SHEET  //  概念設計圖鑑骨架", fill=(224, 106, 38))
    
    # 2. Main Title: FORGE : 堡壘級鍛造戰艦
    # Big Serif Bold White
    # We can draw simulated large bold typography
    draw.text((x, y + 40), "FORGE : 堡壘級鍛造戰艦", fill=(255, 255, 255))
    
    # 3. Subtitle: 槍鐵重裝 ✕ 鍛造黃銅 ✕ 熔爐熾橘 — 工業藍圖簡報模板骨架
    draw.text((x, y + 110), "槍鐵重裝 ✕ 鍛造黃銅 ✕ 熔爐熾橘 — 工業藍圖簡報模板骨架", fill=(136, 146, 160))
    
    # 4. Orange Accent Underline
    draw.rectangle([x, y + 160, x + 160, y + 166], fill=(224, 106, 38))
    
    img.save(output_path, "PNG", optimize=True)
    print(f"[OK] Generated Cover Preview: {output_path} ({width}x{height}, {os.path.getsize(output_path)} bytes)")

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(__file__), "cover_preview_dark.png")
    render_dark_cover(out)
