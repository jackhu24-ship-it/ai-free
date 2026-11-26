"""
PHANToM Grid :: Crimson Void Master Presentation Generator (5 Slides, Dark Space Combat)
"""
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

def build_crimson_deck(output_path: str):
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    
    # Colors
    c_void_bg   = RGBColor(11, 14, 20)       # #0B0E14 (55%)
    c_card_bg   = RGBColor(22, 27, 36)       # #161B24
    c_crimson   = RGBColor(139, 30, 36)      # #8B1E24 (25%)
    c_crimson_hi= RGBColor(166, 38, 44)      # #A6262C
    c_gold      = RGBColor(200, 157, 84)     # #C89D54 (15%)
    c_gold_hi   = RGBColor(224, 184, 107)    # #E0B86B
    c_cyan_ion  = RGBColor(165, 243, 252)    # #A5F3FC (5%)
    c_white     = RGBColor(255, 255, 255)
    c_gray      = RGBColor(140, 152, 170)
    c_border    = RGBColor(45, 55, 70)
    
    blank_layout = prs.slide_layouts[6]
    
    def setup_base(slide, title_en, title_zh):
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
        bg.fill.solid()
        bg.fill.fore_color.rgb = c_void_bg
        bg.line.color.rgb = c_gold
        bg.line.width = Pt(2)
        
        # Banner line
        b_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.6), Inches(11.733), Inches(0.35))
        bp = b_box.text_frame.paragraphs[0]
        bp.text = "PHANTOM GRID  ::  02_CRIMSON_VOID_CINEMATIC  //  DARK SPACE VARIANT"
        bp.font.size = Pt(11)
        bp.font.bold = True
        bp.font.color.rgb = c_gold
        bp.font.name = "Arial"
        
        # Title
        t_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.95), Inches(11.733), Inches(0.6))
        tp = t_box.text_frame.paragraphs[0]
        tp.text = f"{title_en} : {title_zh}"
        tp.font.size = Pt(24)
        tp.font.bold = True
        tp.font.color.rgb = c_white
        tp.font.name = "Georgia"
        
        # Footer
        foot = slide.shapes.add_textbox(Inches(0.8), Inches(6.8), Inches(11.733), Inches(0.35))
        fp = foot.text_frame.paragraphs[0]
        fp.text = "CRIMSON IMPERIAL DREADNOUGHT // SHORT-FORM DYNAMIC SUBTITLE SYSTEM // ZERO RESIDUAL (0.00MB)"
        fp.font.size = Pt(10)
        fp.font.color.rgb = c_gray
        fp.font.name = "Consolas"
        return slide

    # Slide 1: Cover
    s1 = prs.slides.add_slide(blank_layout)
    bg1 = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    bg1.fill.solid()
    bg1.fill.fore_color.rgb = c_void_bg
    bg1.line.color.rgb = c_crimson
    bg1.line.width = Pt(3)
    
    # Left Content
    lx = Inches(1.2)
    ly = Inches(2.3)
    
    tag = s1.shapes.add_textbox(lx, ly, Inches(10.5), Inches(0.45))
    tag.text_frame.paragraphs[0].text = "CRIMSON  VOID  CINEMATIC  //  深空實戰與短影音動態字幕骨架"
    tag.text_frame.paragraphs[0].font.size = Pt(13)
    tag.text_frame.paragraphs[0].font.bold = True
    tag.text_frame.paragraphs[0].font.color.rgb = c_gold
    
    t_box = s1.shapes.add_textbox(lx, ly + Inches(0.55), Inches(11.0), Inches(1.2))
    tp = t_box.text_frame.paragraphs[0]
    tp.text = "IMPERATOR : 血紅帝國無畏旗艦"
    tp.font.size = Pt(46)
    tp.font.bold = True
    tp.font.color.rgb = c_white
    tp.font.name = "Georgia"
    
    sub = s1.shapes.add_textbox(lx, ly + Inches(1.85), Inches(11.0), Inches(0.5))
    sp = sub.text_frame.paragraphs[0]
    sp.text = "深空虛無黑 ✕ 帝國血紅裝甲 ✕ 輝煌聖殿金 ✕ 離子冷藍白 — 9:16 短影音母片"
    sp.font.size = Pt(17)
    sp.font.color.rgb = c_gray
    sp.font.name = "Arial"
    
    # Underline rule
    bar = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, lx, ly + Inches(2.55), Inches(1.6), Inches(0.08))
    bar.fill.solid()
    bar.fill.fore_color.rgb = c_crimson
    bar.line.fill.background()

    # Slide 2: 9:16 High-Angle Diagonal Framing
    s2 = prs.slides.add_slide(blank_layout)
    setup_base(s2, "VERTICAL FRAMING", "9:16 直式高角度俯衝透視運鏡")
    
    c1 = s2.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.7), Inches(5.7), Inches(4.8))
    c1.fill.solid()
    c1.fill.fore_color.rgb = c_card_bg
    c1.line.color.rgb = c_crimson
    c1.line.width = Pt(1.5)
    c1_t = c1.text_frame
    c1_t.margin_left = Inches(0.3)
    c1_t.margin_top = Inches(0.3)
    c1_p1 = c1_t.paragraphs[0]
    c1_p1.text = "透視幾何法則 // PERSPECTIVE GEOMETRY"
    c1_p1.font.size = Pt(13)
    c1_p1.font.color.rgb = c_gold
    c1_p1.font.bold = True
    
    c1_p2 = c1_t.add_paragraph()
    c1_p2.text = "高角度俯衝貫穿軸線"
    c1_p2.font.size = Pt(20)
    c1_p2.font.color.rgb = c_white
    c1_p2.font.bold = True
    c1_p2.font.name = "Georgia"
    
    c1_p3 = c1_t.add_paragraph()
    c1_p3.text = "\n• 構圖動勢：艦體沿左上角推進器噴流處向右下角艦首大角度俯衝，近大遠小強化迫近感。\n• 艦首特寫：右下象限聚集金屬骷髏浮雕、尖刺撞角與展開之血紅裝甲翼，視覺張力極致拉滿。\n• 光影冷暖對比：左上角噴發 `#A5F3FC` 冷白微藍離子電漿光，與背景暗藍深空和血紅漆面形成高飽和碰撞。"
    c1_p3.font.size = Pt(12)
    c1_p3.font.color.rgb = c_gray
    c1_p3.font.name = "Arial"
    
    # Right Image Placeholder
    c2 = s2.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(6.8), Inches(1.7), Inches(5.733), Inches(4.8))
    c2.fill.solid()
    c2.fill.fore_color.rgb = RGBColor(16, 20, 28)
    c2.line.color.rgb = c_gold
    c2.line.width = Pt(2)
    c2_p = c2.text_frame.paragraphs[0]
    c2_p.text = "\n\n\n\n[ 9:16 VERTICAL SHORT-FORM CINEMATIC VIEWPORT ]\n直式高角度俯衝全景樣張預留視窗\n\n• 艦首金屬骷髏雕飾與破艦撞角\n• 側舷展開型血紅太陽能裝甲帆\n• 深邃宇宙暗藍星雲與冷白推進光束"
    c2_p.font.size = Pt(13)
    c2_p.font.color.rgb = c_gray
    c2_p.alignment = PP_ALIGN.CENTER

    # Slide 3: Subtitle Typography & Safe Zone
    s3 = prs.slides.add_slide(blank_layout)
    setup_base(s3, "DYNAMIC SUBTITLES", "短影音高對比字幕與安全區規範")
    
    s3_left = s3.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.7), Inches(5.7), Inches(4.8))
    s3_left.fill.solid()
    s3_left.fill.fore_color.rgb = c_card_bg
    s3_left.line.color.rgb = c_gold
    s3_left.line.width = Pt(1.5)
    s3_lt = s3_left.text_frame
    s3_lt.margin_left = Inches(0.3)
    s3_lt.margin_top = Inches(0.3)
    
    sp1 = s3_lt.paragraphs[0]
    sp1.text = "字幕字型與描邊參數 // TYPOGRAPHY"
    sp1.font.size = Pt(13)
    sp1.font.color.rgb = c_gold
    sp1.font.bold = True
    
    sp2 = s3_lt.add_paragraph()
    sp2.text = "圓潤厚實幾何無襯線體"
    sp2.font.size = Pt(20)
    sp2.font.color.rgb = c_white
    sp2.font.bold = True
    sp2.font.name = "Georgia"
    
    sp3 = s3_lt.add_paragraph()
    sp3.text = "\n• 字型家族：Montserrat ExtraBold / Nunito Black / 台北黑體 ExtraBold。\n• 描邊天條：8px 純黑外描邊 (#000000) 搭配 12px 柔和深色投影。\n• 100% 可讀性：無論背景為金屬反光或深空星雲，文字輪廓一秒辨識。\n• 語意節奏：兩行以內，每行 3~4 個單字（如 Scan new sectors, grab resources）。"
    sp3.font.size = Pt(12)
    sp3.font.color.rgb = c_gray
    sp3.font.name = "Arial"
    
    s3_right = s3.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(6.8), Inches(1.7), Inches(5.733), Inches(4.8))
    s3_right.fill.solid()
    s3_right.fill.fore_color.rgb = c_card_bg
    s3_right.line.color.rgb = c_crimson
    s3_right.line.width = Pt(1.5)
    s3_rt = s3_right.text_frame
    s3_rt.margin_left = Inches(0.3)
    s3_rt.margin_top = Inches(0.3)
    
    rp1 = s3_rt.paragraphs[0]
    rp1.text = "手機畫面安全區 // SAFE ZONE"
    rp1.font.size = Pt(13)
    rp1.font.color.rgb = c_crimson_hi
    rp1.font.bold = True
    
    rp2 = s3_rt.add_paragraph()
    rp2.text = "避開手機 UI 遮擋防線"
    rp2.font.size = Pt(20)
    rp2.font.color.rgb = c_white
    rp2.font.bold = True
    rp2.font.name = "Georgia"
    
    rp3 = s3_rt.add_paragraph()
    rp3.text = "\n• 垂直落點：鎖定畫面下 1/3 處 (Y: 65% ~ 75%)。\n• 底部隔離帶：保留底部 20% 安全淨空，避開進度條、發布者資訊與留言輸入框。\n• 右側隔離帶：保留右側 15% 呼吸帶，避開 TikTok / IG 愛心、轉發與評論按鈕群。\n• 頂部淨空：頂部保留 15% 避開搜尋欄與手機狀態列。"
    rp3.font.size = Pt(12)
    rp3.font.color.rgb = c_gray
    rp3.font.name = "Arial"

    # Slide 4: 55-25-15-5 Dark Space Color System
    s4 = prs.slides.add_slide(blank_layout)
    setup_base(s4, "COLOR DISTRIBUTION", "55-25-15-5 深空實戰色彩矩陣")
    
    color_cards = [
        ("55% 深空虛無黑", "#0B0E14", "全片主畫布基底、太空迷霧與背景星塵", c_void_bg, c_white, c_border),
        ("25% 帝國血紅裝甲", "#8B1E24", "主力戰艦船殼、太陽能裝甲帆與警示焦點", c_crimson, c_white, c_crimson_hi),
        ("15% 輝煌聖殿金", "#C89D54", "金屬骷髏雕飾、尖刺撞角、雕花飾線與數據框", c_gold, c_void_bg, c_gold_hi),
        ("5% 離子冷藍白", "#A5F3FC", "推進器電漿光束、核心能量條與動態字幕文字", c_cyan_ion, c_void_bg, c_white)
    ]
    
    cw = Inches(2.78)
    cg = Inches(0.2)
    for idx, (c_name, c_hex, c_desc, bg_col, tx_col, bd_col) in enumerate(color_cards):
        cx = Inches(0.8) + idx * (cw + cg)
        box = s4.shapes.add_shape(MSO_SHAPE.RECTANGLE, cx, Inches(1.7), cw, Inches(4.8))
        box.fill.solid()
        box.fill.fore_color.rgb = bg_col
        box.line.color.rgb = bd_col
        box.line.width = Pt(2)
        
        bt = box.text_frame
        bt.margin_left = Inches(0.2)
        bt.margin_right = Inches(0.2)
        bt.margin_top = Inches(0.3)
        
        bp1 = bt.paragraphs[0]
        bp1.text = c_name
        bp1.font.size = Pt(16)
        bp1.font.bold = True
        bp1.font.color.rgb = tx_col
        bp1.font.name = "Georgia"
        
        bp2 = bt.add_paragraph()
        bp2.text = c_hex
        bp2.font.size = Pt(13)
        bp2.font.bold = True
        bp2.font.color.rgb = tx_col
        bp2.font.name = "Consolas"
        
        bp3 = bt.add_paragraph()
        bp3.text = f"\n[ 應用角色說明 ]\n\n{c_desc}"
        bp3.font.size = Pt(11)
        bp3.font.color.rgb = tx_col
        bp3.font.name = "Arial"

    prs.save(output_path)
    print(f"[OK] Successfully built Crimson Void Presentation: {output_path} ({os.path.getsize(output_path)} bytes)")

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(__file__), "crimson_void_template.pptx")
    build_crimson_deck(out)
