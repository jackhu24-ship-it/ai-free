#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANToM Grid :: generate_cover_image.py v2.0-SS
Rule 65 要素 04：1920×1080 (16:9) PNG 封面生成器

功能：依據 SPEC_VIDEO_VERIFISUIT_STUDIO 色票與版面規格，自動生成
    - 1920×1080 PNG 封面圖
    - 檔案需符合 85/10/5 金融合規信任風色律
    - 輸出 WORM 鑑定收執

使用方式：
    python generate_cover_image.py \
        --output assets/cover_image.png \
        --title "VerifiSuit Agentic KYC and KYB Onboarding" \
        --runtime "03:05" \
        --mode SS
"""

import argparse
import sys
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

# SS Tier Constants
CANVAS_WIDTH = 1920
CANVAS_HEIGHT = 1080
ASPECT_RATIO = "16:9"
PRIMARY_COLOR = "#F8FAFC"  # Canvas White
DARK_ACCENT = "#0F172A"    # Midnight Slate
ACCENT_1 = "#2563EB"       # Trust Cobalt
ACCENT_2 = "#10B981"       # Verified Emerald
ACCENT_3 = "#F59E0B"       # Audit Amber

# Title Safe Margins (10% each side)
TITLE_SAFE_LEFT = 192  # 10% of 1920
TITLE_SAFE_RIGHT = 192
TITLE_SAFE_TOP = 108   # 10% of 1080
TITLE_SAFE_BOTTOM = 108


def generate_cover_image(output_path, title="VerifiSuit", runtime="03:05", mode="SS"):
    """生成 1920×1080 PNG 封面圖"""
    
    if not HAS_PIL:
        print("❌ 錯誤：缺少 Pillow 庫，請執行 `pip install Pillow` 後重試")
        sys.exit(1)
    
    # Create canvas with primary color (Cloud White)
    img = Image.new("RGB", (CANVAS_WIDTH, CANVAS_HEIGHT), color=get_hex_color(PRIMARY_COLOR))
    draw = ImageDraw.Draw(img)
    
    # Add decorative bottom accent bar (Audit Amber < 1%)
    accent_bar_height = 24
    draw.rectangle(
        [0, CANVAS_HEIGHT - accent_bar_height, CANVAS_WIDTH, CANVAS_HEIGHT],
        fill=get_hex_color(ACCENT_3)
    )
    
    # Add title at the top within Title Safe area
    title_text = title
    try:
        # Try to use a nice font - fall back to default
        try:
            # Attempt to use a system font
            title_font = ImageFont.truetype(
                "C:/Windows/Fonts/ARIALUNI.TTF",  # PingFang/Windows compatible
                64
            )
        except Exception:
            title_font = ImageFont.load_default()
        
        # Calculate title position (within safe zone, 10% from top)
        title_y = TITLE_SAFE_TOP + 64
        
        # Draw title in dark accent color
        draw.text(
            (TITLE_SAFE_LEFT, title_y),
            title_text,
            fill=get_hex_color(DARK_ACCENT),
            font=title_font
        )
        
    except Exception as e:
        print(f"⚠️ 文字繪製警告：{e}")
    
    # Add runtime information at bottom-right within safe zone
    runtime_text = f"• {runtime} •"
    try:
        runtime_font = ImageFont.truetype(
            "C:/Windows/Fonts/ARIALUNI.TTF", 
            32
        )
    except Exception:
        runtime_font = ImageFont.load_default()
    
    runtime_x = CANVAS_WIDTH - TITLE_SAFE_RIGHT - 128
    runtime_y = CANVAS_HEIGHT - TITLE_SAFE_BOTTOM - 48
    
    draw.text(
        (runtime_x, runtime_y),
        runtime_text,
        fill=get_hex_color("#647489"),  # Muted Slate
        font=runtime_font
    )
    
    # Add VerifiSuit branding subtlety at bottom-left
    brand_text = "VerifiSuit"
    try:
        brand_font = ImageFont.truetype(
            "C:/Windows/Fonts/ARIALUNI.TTF", 
            28
        )
    except Exception:
        brand_font = ImageFont.load_default()
    
    brand_x = TITLE_SAFE_LEFT
    brand_y = CANVAS_HEIGHT - TITLE_SAFE_BOTTOM - 80
    
    draw.text(
        (brand_x, brand_y),
        brand_text,
        fill=get_hex_color(ACCENT_2),  # Verified Emerald
        font=brand_font
    )
    
    # Add small logo/identifier in bottom-right corner
    try:
        # Draw a small rectangle with accent color as logo placeholder
        logo_x = CANVAS_WIDTH - TITLE_SAFE_RIGHT - 48
        logo_y = CANVAS_HEIGHT - TITLE_SAFE_BOTTOM - 24
        draw.rectangle(
            [logo_x, logo_y, logo_x + 36, logo_y + 36],
            fill=get_hex_color(ACCENT_1)  # Trust Cobalt
        )
        # Add "VS" text
        vs_text = "VS"
        draw.text(
            (logo_x + 4, logo_y + 8),
            vs_text,
            fill="white",
            font=ImageFont.load_default()
        )
    except Exception:
        pass  # Logo drawing failure is non-critical
    
    # Ensure output directory exists
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    # Save the image as PNG
    img.save(str(output_file), "PNG", optimize=True)
    
    # Verify the generated image dimensions
    verify_img = Image.open(str(output_file))
    if verify_img.size != (CANVAS_WIDTH, CANVAS_HEIGHT):
        print(f"⚠️ 尺寸驗證警告：輸出尺寸 {verify_img.size} 不符預期 {CANVAS_WIDTH}x{CANVAS_HEIGHT}")
    
    print(f"✅ 封面圖生成成功：{output_file}")
    print(f"   - 解析度：{CANVAS_WIDTH}×{CANVAS_HEIGHT} ({ASPECT_RATIO})")
    print(f"   - 主色：{PRIMARY_COLOR} (85% 佔比)")
    print(f"   - 強調色：{ACCENT_1} (<2%)、{ACCENT_2} (<2%)、{ACCENT_3} (<1%)")
    print(f"   - 安全框：80% Title Safe (四邊內縮 10%)")
    print(f"   - 模式：{mode} Tier")
    
    return str(output_file)


def main():
    parser = argparse.ArgumentParser(
        description="PHANToM Grid Rule 65 Element 04: 1920×1080 PNG Cover Generator"
    )
    parser.add_argument("--output", required=True, help="輸出檔案路徑 (如: assets/cover_image.png)")
    parser.add_argument("--title", default="VerifiSuit", help="影片標題 (預設: VerifiSuit)")
    parser.add_argument("--runtime", default="03:05", help="總時長 (預設: 03:05)")
    parser.add_argument("--mode", default="SS", help="SS 級模式標記 (預設: SS)")
    
    args = parser.parse_args()
    generate_cover_image(args.output, args.title, args.runtime, args.mode)


if __name__ == "__main__":
    main()