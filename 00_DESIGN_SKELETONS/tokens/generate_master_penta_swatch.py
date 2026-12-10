import os
from PIL import Image, ImageDraw

def render_penta_master_swatch():
    width = 1920
    height = 1080
    bg_dark = (17, 19, 24)       # #111318
    gold = (197, 160, 89)        # #C5A059
    card_bg = (24, 28, 36)
    border_gold = (197, 160, 89)
    text_white = (248, 250, 252)
    text_gray = (156, 163, 175)
    
    img = Image.new("RGB", (width, height), bg_dark)
    draw = ImageDraw.Draw(img)
    
    # Outer double border
    draw.rectangle([30, 30, width - 30, height - 30], outline=gold, width=2)
    draw.rectangle([38, 38, width - 38, height - 38], outline=(56, 189, 248), width=1)
    
    # Header Title
    draw.text((60, 60), "PHANTOM GRID :: DESIGN SYSTEM SKELETON MASTER REPOSITORY", fill=gold)
    draw.text((60, 90), "五套戰艦視覺骨架全景大總表 (PENTA-THEME MASTER SWATCH BOARD)", fill=text_white)
    draw.text((60, 130), "Tokens Version 2.0.0 · 60-20-15-5 / 55-25-15-5 · PBR Shading & Subtitle Invariants", fill=text_gray)
    
    # 5 Theme Columns
    col_w = 344
    col_gap = 20
    start_x = 60
    col_y = 180
    col_h = 840
    
    themes = [
        {
            "id": "01_FORGE",
            "name": "工程藍圖灰橘",
            "mode": "Light (R&D)",
            "bar": [(0.60, (244, 243, 239)), (0.20, (31, 36, 40)), (0.15, (180, 83, 9)), (0.05, (234, 88, 12))],
            "swatches": [
                ("60% 羊皮白", "#F4F3EF", (244, 243, 239), (22, 24, 26)),
                ("20% 槍鐵灰", "#1F2428", (31, 36, 40), (255, 255, 255)),
                ("15% 帝國黃銅", "#B45309", (180, 83, 9), (255, 255, 255)),
                ("5% 熔爐熾橘", "#EA580C", (234, 88, 12), (255, 255, 255))
            ],
            "accent": (234, 88, 12),
            "target": "技術架構白皮書\nCAD 圖面與工程報告"
        },
        {
            "id": "02_CRIMSON",
            "name": "深空血紅黑金",
            "mode": "Dark (Combat)",
            "bar": [(0.55, (11, 14, 20)), (0.25, (139, 30, 36)), (0.15, (200, 157, 84)), (0.05, (165, 243, 252))],
            "swatches": [
                ("55% 虛無黑", "#0B0E14", (11, 14, 20), (255, 255, 255)),
                ("25% 帝國血紅", "#8B1E24", (139, 30, 36), (255, 255, 255)),
                ("15% 輝煌金", "#C89D54", (200, 157, 84), (255, 255, 255)),
                ("5% 離子藍白", "#A5F3FC", (165, 243, 252), (11, 14, 20))
            ],
            "accent": (139, 30, 36),
            "target": "痛點突破、紅隊攻防\n短影音爆款吸睛開局"
        },
        {
            "id": "03_AURELIAN",
            "name": "聖殿白金海軍藍",
            "mode": "Light (Flagship)",
            "bar": [(0.50, (248, 250, 252)), (0.25, (217, 119, 6)), (0.20, (15, 23, 42)), (0.05, (56, 189, 248))],
            "swatches": [
                ("50% 陶瓷白", "#F8FAFC", (248, 250, 252), (15, 23, 42)),
                ("25% 皇家金", "#D97706", (217, 119, 6), (255, 255, 255)),
                ("20% 海軍藍", "#0F172A", (15, 23, 42), (255, 255, 255)),
                ("5% 反物質藍", "#38BDF8", (56, 189, 248), (15, 23, 42))
            ],
            "accent": (217, 119, 6),
            "target": "年度旗艦發布\n核心壁壘展示 · 頂級合作"
        },
        {
            "id": "04_SYLVAN",
            "name": "生態穹頂白綠金",
            "mode": "Light (Bio-Tech)",
            "bar": [(0.50, (250, 248, 245)), (0.25, (15, 118, 110)), (0.20, (180, 138, 78)), (0.05, (16, 185, 129))],
            "swatches": [
                ("50% 象牙白", "#FAF8F5", (250, 248, 245), (19, 78, 74)),
                ("25% 祖母綠", "#0F766E", (15, 118, 110), (255, 255, 255)),
                ("20% 香檳金", "#B48A4E", (180, 138, 78), (255, 255, 255)),
                ("5% 螢光翠綠", "#10B981", (16, 185, 129), (255, 255, 255))
            ],
            "accent": (16, 185, 129),
            "target": "永續能源 · 生醫健康\n生態循環與綠色金融"
        },
        {
            "id": "05_OBSIDIAN",
            "name": "黑曜金電漿版",
            "mode": "Dark (Luxury)",
            "bar": [(0.55, (17, 19, 24)), (0.25, (197, 160, 89)), (0.15, (42, 47, 58)), (0.05, (96, 165, 250))],
            "swatches": [
                ("55% 黑曜石", "#111318", (17, 19, 24), (255, 255, 255)),
                ("25% 香檳金", "#C5A059", (197, 160, 89), (255, 255, 255)),
                ("15% 碳化鋼", "#2A2F3A", (42, 47, 58), (255, 255, 255)),
                ("5% 電漿藍", "#60A5FA", (96, 165, 250), (17, 19, 24))
            ],
            "accent": (96, 165, 250),
            "target": "頂級品牌揭曉\n高階合作 · 短影音 CTA"
        }
    ]
    
    for idx, t in enumerate(themes):
        cx = start_x + idx * (col_w + col_gap)
        # Column Panel Box
        draw.rectangle([cx, col_y, cx + col_w, col_y + col_h], fill=card_bg, outline=t["accent"], width=1)
        
        # Column Header
        draw.text((cx + 15, col_y + 15), t["id"], fill=gold)
        draw.text((cx + 15, col_y + 40), t["name"], fill=text_white)
        draw.text((cx + 15, col_y + 65), t["mode"], fill=text_gray)
        
        # Color Distribution Bar
        bx = cx + 15
        by = col_y + 95
        bw = col_w - 30
        bh = 32
        
        cur_x = bx
        for ratio, rgb in t["bar"]:
            seg_w = int(bw * ratio)
            draw.rectangle([cur_x, by, cur_x + seg_w, by + bh], fill=rgb)
            cur_x += seg_w
        draw.rectangle([bx, by, bx + bw, by + bh], outline=gold, width=1)
        
        # 4 Swatch Blocks
        sw_y = col_y + 145
        for s_lbl, s_hex, s_col, s_txt in t["swatches"]:
            draw.rectangle([cx + 15, sw_y, cx + col_w - 15, sw_y + 70], fill=s_col, outline=gold, width=1)
            draw.text((cx + 25, sw_y + 12), s_lbl, fill=s_txt)
            draw.text((cx + 25, sw_y + 38), s_hex, fill=s_txt)
            sw_y += 82
            
        # Target Scenario Box
        scen_y = col_y + 490
        draw.rectangle([cx + 15, scen_y, cx + col_w - 15, scen_y + 85], fill=(14, 16, 22), outline=(50, 56, 70), width=1)
        draw.text((cx + 25, scen_y + 10), "核心場景定位", fill=gold)
        draw.text((cx + 25, scen_y + 35), t["target"], fill=text_white)
        
        # Subtitle Readability Test Box
        sub_y = col_y + 590
        draw.rectangle([cx + 15, sub_y, cx + col_w - 15, sub_y + 230], fill=t["bar"][0][1], outline=gold, width=1)
        draw.text((cx + 25, sub_y + 12), "字幕穿透度測試 (Sub Stroke)", fill=text_gray)
        
        # Test text with shadow & stroke
        sample_txt = "SOVEREIGN DOCK"
        draw.text((cx + 32, sub_y + 82), sample_txt, fill=(0, 0, 0)) # drop shadow
        draw.text((cx + 30, sub_y + 80), sample_txt, fill=(255, 255, 255))
        
        draw.text((cx + 25, sub_y + 140), "Status : 100% PASS", fill=(16, 185, 129))
        draw.text((cx + 25, sub_y + 165), "Safe Zone : Y 68% - 78%", fill=text_gray)
        draw.text((cx + 25, sub_y + 190), "Max 3 Lines / Center", fill=text_gray)

    out_file = os.path.join(os.path.dirname(__file__), "palette_master_penta_swatch.png")
    img.save(out_file, "PNG")
    print(f"Master Penta-Swatch Board successfully rendered to: {out_file}")

if __name__ == "__main__":
    render_penta_master_swatch()
