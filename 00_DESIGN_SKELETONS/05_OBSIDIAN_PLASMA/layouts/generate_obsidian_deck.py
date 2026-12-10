"""
PHANToM Grid :: Obsidian Plasma Master Presentation Generator (5 Slides, Dark Luxury Brand Reveal)
"""
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

def build_obsidian_deck(output_path: str):
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    
    # 55-25-15-5 Obsidian Colors
    c_obsidian   = RGBColor(17, 19, 24)       # #111318 (55%)
    c_card_bg    = RGBColor(26, 29, 36)       # #1A1D24
    c_carbon     = RGBColor(42, 47, 58)       # #2A2F3A (15%)
    c_gold       = RGBColor(197, 160, 89)     # #C5A059 (25%)
    c_gold_hi    = RGBColor(212, 175, 55)     # #D4AF37
    c_plasma_vi  = RGBColor(129, 140, 248)    # #818CF8 (5%)
    c_plasma_bl  = RGBColor(96, 165, 250)     # #60A5FA
    c_plasma_pur = RGBColor(192, 132, 252)    # #C084FC
    c_white      = RGBColor(255, 255, 255)
    c_gray       = RGBColor(140, 150, 165)
    c_border     = RGBColor(50, 58, 70)
    
    blank_layout = prs.slide_layouts[6]
    
    def setup_base(slide, title_en, title_zh):
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
        bg.fill.solid()
        bg.fill.fore_color.rgb = c_obsidian
        bg.line.color.rgb = c_gold
        bg.line.width = Pt(2.5)
        
        # Banner Line
        b_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.6), Inches(11.733), Inches(0.35))
        bp = b_box.text_frame.paragraphs[0]
        bp.text = "PHANTOM GRID  ::  05_OBSIDIAN_PLASMA  //  DARK LUXURY BRAND REVEAL"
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
        fp.text = "OBSIDIAN & GOLD PLASMA DREADNOUGHT // 4-STAGE SHORT SCRIPT FUNNEL // ZERO RESIDUAL (0.00MB)"
        fp.font.size = Pt(10)
        fp.font.color.rgb = c_gray
        fp.font.name = "Consolas"
        return slide

    # Slide 1: Cover
    s1 = prs.slides.add_slide(blank_layout)
    bg1 = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    bg1.fill.solid()
    bg1.fill.fore_color.rgb = c_obsidian
    bg1.line.color.rgb = c_gold
    bg1.line.width = Pt(3)
    
    lx = Inches(1.2)
    ly = Inches(2.3)
    
    tag = s1.shapes.add_textbox(lx, ly, Inches(10.5), Inches(0.45))
    tag.text_frame.paragraphs[0].text = "OBSIDIAN  PLASMA  //  黑曜金電漿旗艦與品牌揭曉收尾骨架"
    tag.text_frame.paragraphs[0].font.size = Pt(13)
    tag.text_frame.paragraphs[0].font.bold = True
    tag.text_frame.paragraphs[0].font.color.rgb = c_gold
    
    t_box = s1.shapes.add_textbox(lx, ly + Inches(0.55), Inches(11.0), Inches(1.2))
    tp = t_box.text_frame.paragraphs[0]
    tp.text = "OBSIDIAN : 黑曜金輝無畏艦"
    tp.font.size = Pt(46)
    tp.font.bold = True
    tp.font.color.rgb = c_white
    tp.font.name = "Georgia"
    
    sub = s1.shapes.add_textbox(lx, ly + Inches(1.85), Inches(11.0), Inches(0.5))
    sp = sub.text_frame.paragraphs[0]
    sp.text = "黑曜石裝甲黑 ✕ 皇室香檳浮雕金 ✕ 碳纖暗鐵灰 ✕ 星雲電漿藍紫 — 頂級品牌母片"
    sp.font.size = Pt(17)
    sp.font.color.rgb = c_gray
    sp.font.name = "Arial"
    
    bar = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, lx, ly + Inches(2.55), Inches(1.6), Inches(0.08))
    bar.fill.solid()
    bar.fill.fore_color.rgb = c_gold
    bar.line.fill.background()

    # Slide 2: Low-Angle Perspective & Wing-like Armor Fins
    s2 = prs.slides.add_slide(blank_layout)
    setup_base(s2, "LOW-ANGLE PERSPECTIVE", "仰角巨艦迫近透視與羽翼裝甲鰭")
    
    c1 = s2.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.7), Inches(5.7), Inches(4.8))
    c1.fill.solid()
    c1.fill.fore_color.rgb = c_card_bg
    c1.line.color.rgb = c_gold
    c1.line.width = Pt(1.5)
    c1_t = c1.text_frame
    c1_t.margin_left = Inches(0.3)
    c1_t.margin_top = Inches(0.3)
    
    p1 = c1_t.paragraphs[0]
    p1.text = "崇高仰角視覺透視 // MONUMENTAL FRAMING"
    p1.font.size = Pt(13)
    p1.font.color.rgb = c_gold
    p1.font.bold = True
    
    p2 = c1_t.add_paragraph()
    p2.text = "自下而上神明降臨感"
    p2.font.size = Pt(20)
    p2.font.color.rgb = c_white
    p2.font.bold = True
    p2.font.name = "Georgia"
    
    p3 = c1_t.add_paragraph()
    p3.text = "\n• 透視角度：鏡頭自艦體前下方仰視，近景流線型艦首穹頂極度迫近，壓迫感拉滿。\n• 羽翼裝甲鰭：兩側對稱向外展開多層羽翼狀裝甲鰭，增強大氣煞車與空間力場穩定。\n• 舷側四聯砲陣：沿黑曜石船身兩側整齊排布密集的四聯裝重型動能巨砲。\n• 奢華浮雕：深沉黑曜石金屬裝甲上鑲嵌立體香檳金巴洛克浮雕，彰顯皇家旗艦威儀。"
    p3.font.size = Pt(12)
    p3.font.color.rgb = c_gray
    p3.font.name = "Arial"
    
    c2 = s2.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(6.8), Inches(1.7), Inches(5.733), Inches(4.8))
    c2.fill.solid()
    c2.fill.fore_color.rgb = RGBColor(12, 13, 18)
    c2.line.color.rgb = c_plasma_vi
    c2.line.width = Pt(2)
    c2_p = c2.text_frame.paragraphs[0]
    c2_p.text = "\n\n\n\n[ 9:16 LOW-ANGLE MONUMENTAL VIEWPORT ]\n前下方仰角巨艦迫近原寸樣張視窗\n\n• 黑曜石金屬船體與香檳金浮雕\n• 層疊展開型羽翼狀裝甲鰭\n• 艦首縱向裂開之藍紫電漿能量槽"
    c2_p.font.size = Pt(13)
    c2_p.font.color.rgb = RGBColor(190, 200, 220)
    c2_p.alignment = PP_ALIGN.CENTER

    # Slide 3: Blue-Violet Plasma Rift & Thruster Violet Halo
    s3 = prs.slides.add_slide(blank_layout)
    setup_base(s3, "PLASMA PROPULSION", "藍紫電漿能量槽與後方紫白光暈")
    
    r1 = s3.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.7), Inches(5.7), Inches(4.8))
    r1.fill.solid()
    r1.fill.fore_color.rgb = c_card_bg
    r1.line.color.rgb = c_plasma_bl
    r1.line.width = Pt(1.5)
    r1_t = r1.text_frame
    r1_t.margin_left = Inches(0.3)
    r1_t.margin_top = Inches(0.3)
    
    rp1 = r1_t.paragraphs[0]
    rp1.text = "艦首中央裂隙 // PLASMA RIFT"
    rp1.font.size = Pt(13)
    rp1.font.color.rgb = c_plasma_bl
    rp1.font.bold = True
    
    rp2 = r1_t.add_paragraph()
    rp2.text = "高壓藍紫電漿能量核心"
    rp2.font.size = Pt(20)
    rp2.font.color.rgb = c_white
    rp2.font.bold = True
    rp2.font.name = "Georgia"
    
    rp3 = r1_t.add_paragraph()
    rp3.text = "\n• 核心構造：艦首正中縱向裂開深邃電漿能量槽，躍動 `#818CF8` 藍紫電弧。\n• 能量引導：直接連接艦體中央主反應爐，為艦首主砲與前方偏向力場提供充能。\n• 視覺焦點：在暗黑船殼上形成極高飽和度之冷色光點，第一秒牢牢鎖住眼球。"
    rp3.font.size = Pt(12)
    rp3.font.color.rgb = c_gray
    rp3.font.name = "Arial"
    
    r2 = s3.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(6.8), Inches(1.7), Inches(5.733), Inches(4.8))
    r2.fill.solid()
    r2.fill.fore_color.rgb = c_card_bg
    r2.line.color.rgb = c_plasma_pur
    r2.line.width = Pt(1.5)
    r2_t = r2.text_frame
    r2_t.margin_left = Inches(0.3)
    r2_t.margin_top = Inches(0.3)
    
    tp1 = r2_t.paragraphs[0]
    tp1.text = "艦尾推進矩陣 // VIOLET HALO"
    tp1.font.size = Pt(13)
    tp1.font.color.rgb = c_plasma_pur
    tp1.font.bold = True
    
    tp2 = r2_t.add_paragraph()
    tp2.text = "四聯裝高熱紫白引擎光暈"
    tp2.font.size = Pt(20)
    tp2.font.color.rgb = c_white
    tp2.font.bold = True
    tp2.font.name = "Georgia"
    
    tp3 = r2_t.add_paragraph()
    tp3.text = "\n• 推進規格：後方佈設四具大型聚變反應推進器，噴射高熱紫白電漿焰流。\n• 暮光光暈：在深空暖灰塵埃與星雲中暈染出 `#C084FC` 紫色大氣透光光暈。\n• 深度層次：前景深邃黑曜金與遠景高亮紫白尾焰形成極強縱深透視。"
    tp3.font.size = Pt(12)
    tp3.font.color.rgb = c_gray
    tp3.font.name = "Arial"

    # Slide 4: 4-Stage High-Conversion Funnel & Brand Reveal CTA
    s4 = prs.slides.add_slide(blank_layout)
    setup_base(s4, "4-STAGE SCRIPT FUNNEL", "短影音四段式高轉換漏斗閉環")
    
    stages = [
        ("STAGE 1: 探索誘因 (0.0s~2.5s)", "Scan new sectors, grab resources", "血紅戰艦俯衝，擊碎星雲，建立好奇心", c_gold),
        ("STAGE 2: 規模鋪陳 (2.5s~5.5s)", "...massive space battles everywhere", "白金巡洋艦編隊掠過大氣邊界，鋪陳宏大感", c_gray),
        ("STAGE 3: 情緒高點 (5.5s~8.5s)", "This thing looks absolutely unstoppable", "聖殿旗艦正面撞臉齊射，第一人稱震撼引爆", c_plasma_vi),
        ("STAGE 4: 品牌收尾 (8.5s~12.0s)", "That's the reason I got hooked on [BRAND]", "黑曜金旗艦迫近，共鳴自然收束至品牌揭曉", c_plasma_bl)
    ]
    
    for i, (st_name, st_en, st_desc, st_col) in enumerate(stages):
        sy = Inches(1.7) + i * Inches(1.2)
        s_box = s4.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), sy, Inches(11.733), Inches(1.05))
        s_box.fill.solid()
        s_box.fill.fore_color.rgb = c_card_bg
        s_box.line.color.rgb = st_col
        s_box.line.width = Pt(1.5)
        
        st = s_box.text_frame
        st.margin_left = Inches(0.3)
        st.margin_top = Inches(0.15)
        
        sp1 = st.paragraphs[0]
        sp1.text = st_name
        sp1.font.size = Pt(11)
        sp1.font.color.rgb = st_col
        sp1.font.bold = True
        
        sp2 = st.add_paragraph()
        sp2.text = f"\"{st_en}\"  —  {st_desc}"
        sp2.font.size = Pt(14)
        sp2.font.color.rgb = c_white
        sp2.font.bold = True
        sp2.font.name = "Georgia"

    # Slide 5: 55-25-15-5 Color Matrix
    s5 = prs.slides.add_slide(blank_layout)
    setup_base(s5, "COLOR ARCHITECTURE", "55-25-15-5 黑曜金電漿奢華色彩矩陣")
    
    colors = [
        ("55% 黑曜石裝甲黑", "#111318", "全片主畫布基底、高光反射船殼與深空暮光", c_obsidian, c_white, c_gold),
        ("25% 皇室香檳浮雕金", "#C5A059", "立體巴洛克浮雕、羽翼鰭飾邊、標題金框", c_gold, c_obsidian, c_gold_hi),
        ("15% 碳纖維暗鐵灰", "#2A2F3A", "四聯砲塔基座、次級數據卡片、結構隔板", c_carbon, c_white, c_border),
        ("5% 星雲電漿藍紫", "#818CF8", "艦首電漿裂隙、引擎紫色光暈、CTA 品牌關鍵字", c_plasma_vi, c_obsidian, c_plasma_bl)
    ]
    
    cw = Inches(2.78)
    cg = Inches(0.2)
    for idx, (c_name, c_hex, c_desc, bg_col, tx_col, bd_col) in enumerate(colors):
        cx = Inches(0.8) + idx * (cw + cg)
        box = s5.shapes.add_shape(MSO_SHAPE.RECTANGLE, cx, Inches(1.7), cw, Inches(4.8))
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
    print(f"[OK] Successfully built Obsidian Presentation: {output_path} ({os.path.getsize(output_path)} bytes)")

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(__file__), "obsidian_plasma_template.pptx")
    build_obsidian_deck(out)
