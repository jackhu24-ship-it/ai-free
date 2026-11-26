"""
PHANToM Grid :: Forge Concept Blueprint PowerPoint Master Template Generator
Builds forge_template.pptx with pre-configured color tokens and multi-panel layout.
"""
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

def create_forge_template(output_path: str):
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    prs = Presentation()
    # 16:9 widescreen
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    
    # Colors
    c_parchment = RGBColor(235, 238, 242)   # #EBEEF2 (60%)
    c_panel_bg  = RGBColor(244, 246, 248)   # #F4F6F8
    c_gunmetal  = RGBColor(28, 31, 38)      # #1C1F26 (20%)
    c_brass     = RGBColor(197, 160, 89)    # #C5A059 (15%)
    c_orange    = RGBColor(255, 109, 0)     # #FF6D00 (5%)
    c_crimson   = RGBColor(180, 40, 40)     # #B42828
    c_muted     = RGBColor(80, 88, 105)     # #505869
    c_white     = RGBColor(255, 255, 255)
    
    blank_layout = prs.slide_layouts[6]
    
    # ==========================================
    # SLIDE 1: Cover / Master Title Slide
    # ==========================================
    slide1 = prs.slides.add_slide(blank_layout)
    # Background
    bg1 = slide1.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    bg1.fill.solid()
    bg1.fill.fore_color.rgb = c_parchment
    bg1.line.color.rgb = c_brass
    bg1.line.width = Pt(3)
    
    # Top banner bar
    banner = slide1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(0.8), Inches(11.733), Inches(0.5))
    banner.fill.solid()
    banner.fill.fore_color.rgb = c_gunmetal
    banner.line.fill.background()
    p_b = banner.text_frame.paragraphs[0]
    p_b.text = "PHANTOM GRID  ::  SOVEREIGN TECHNICAL BLUEPRINT ARCHIVE"
    p_b.font.size = Pt(12)
    p_b.font.color.rgb = c_brass
    p_b.font.bold = True
    p_b.alignment = PP_ALIGN.LEFT
    
    # Main Title
    title_box = slide1.shapes.add_textbox(Inches(0.8), Inches(2.2), Inches(11.733), Inches(2.2))
    tf = title_box.text_frame
    p1 = tf.paragraphs[0]
    p1.text = "FORGE CONCEPT BLUEPRINT"
    p1.font.size = Pt(54)
    p1.font.color.rgb = c_gunmetal
    p1.font.bold = True
    p1.font.name = "Georgia"
    
    p2 = tf.add_paragraph()
    p2.text = "WARHAMMER 40K GOTHIC INDUSTRIAL  x  STEAMPUNK TECHNICAL SPECIFICATION"
    p2.font.size = Pt(20)
    p2.font.color.rgb = c_brass
    p2.font.bold = True
    p2.font.name = "Arial"
    
    # Ratio Badges
    r_bar = slide1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(4.8), Inches(11.733), Inches(0.6))
    r_bar.fill.solid()
    r_bar.fill.fore_color.rgb = c_gunmetal
    r_p = r_bar.text_frame.paragraphs[0]
    r_p.text = "60% PARCHMENT (#EBEEF2)  |  20% GUNMETAL IRON (#1C1F26)  |  15% BRASS GOLD (#C5A059)  |  5% FURNACE ORANGE (#FF6D00)"
    r_p.font.size = Pt(13)
    r_p.font.color.rgb = c_white
    r_p.font.bold = True
    r_p.alignment = PP_ALIGN.CENTER
    
    # Footer
    foot = slide1.shapes.add_textbox(Inches(0.8), Inches(6.5), Inches(11.733), Inches(0.5))
    fp = foot.text_frame.paragraphs[0]
    fp.text = "CLASSIFIED COVENANT ARCHIVE // PHANTOM GRID PROTOCOL // MASTER SKELETON v1.0.0"
    fp.font.size = Pt(11)
    fp.font.color.rgb = c_muted
    
    # ==========================================
    # SLIDE 2: Multi-Panel Blueprint Slide
    # ==========================================
    slide2 = prs.slides.add_slide(blank_layout)
    bg2 = slide2.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    bg2.fill.solid()
    bg2.fill.fore_color.rgb = c_parchment
    bg2.line.color.rgb = c_brass
    bg2.line.width = Pt(2)
    
    # Header
    h_box = slide2.shapes.add_textbox(Inches(0.6), Inches(0.4), Inches(12.133), Inches(0.6))
    hp = h_box.text_frame.paragraphs[0]
    hp.text = "BASTION-CLASS FORGE BATTLESHIP // TECHNICAL BLUEPRINT SHEET"
    hp.font.size = Pt(22)
    hp.font.color.rgb = c_gunmetal
    hp.font.bold = True
    hp.font.name = "Georgia"
    
    # Left Card: Stats
    card1 = slide2.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(1.2), Inches(3.6), Inches(4.5))
    card1.fill.solid()
    card1.fill.fore_color.rgb = c_panel_bg
    card1.line.color.rgb = c_gunmetal
    card1.line.width = Pt(1.5)
    c1_tf = card1.text_frame
    c1_p = c1_tf.paragraphs[0]
    c1_p.text = "[ ZONE 2: STATS & IDENTIFICATION ]\n\n• MODEL: BASTION-CLASS\n• DISPLACEMENT: 8.4 MEGATONS\n• LENGTH: 1,245.0 METERS\n\n[ COMBAT RATINGS ]\n- FIREPOWER: S [ 98% ]\n- ARMOR PLATING: S [ 95% ]\n- MOBILITY: B [ 62% ]\n- TARGETING RANGE: A+ [ 88% ]"
    c1_p.font.size = Pt(13)
    c1_p.font.color.rgb = c_gunmetal
    c1_p.font.name = "Consolas"
    
    # Center Card: Hero 3/4 Perspective Viewport
    card2 = slide2.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(4.4), Inches(1.2), Inches(5.2), Inches(4.5))
    card2.fill.solid()
    card2.fill.fore_color.rgb = c_white
    card2.line.color.rgb = c_brass
    card2.line.width = Pt(2)
    c2_p = card2.text_frame.paragraphs[0]
    c2_p.text = "[ ZONE 3: HERO 3/4 ISOMETRIC PERSPECTIVE VIEWPORT ]\n\n(Placeholder for 3/4 Isometric Perspective Render)\n\n• Dramatic Volumetric Rim Lighting\n• Prow Ram Plating & Boiler Chimney Smoke\n• Gothic Cathedral Bulkheads & Brass Filigree"
    c2_p.font.size = Pt(13)
    c2_p.font.color.rgb = c_muted
    c2_p.alignment = PP_ALIGN.CENTER
    
    # Right Card: Detail Insets
    card3 = slide2.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(9.8), Inches(1.2), Inches(2.933), Inches(4.5))
    card3.fill.solid()
    card3.fill.fore_color.rgb = c_panel_bg
    card3.line.color.rgb = c_gunmetal
    card3.line.width = Pt(1.5)
    c3_p = card3.text_frame.paragraphs[0]
    c3_p.text = "[ ZONE 5: DETAIL INSETS ]\n\n[ INSET 01: PROW RAM ]\nTriple-layer TC4 titanium ramming prow with reinforced gothic ribs.\n\n[ INSET 02: ENGINE CORE ]\nQuadruple plasma fusion boiler with thermal exhaust vents."
    c3_p.font.size = Pt(12)
    c3_p.font.color.rgb = c_gunmetal
    
    # Bottom Strip (4 columns)
    bot_y = Inches(5.9)
    bot_h = Inches(1.1)
    col_w = Inches(2.88)
    col_gap = Inches(0.2)
    modules = ["01 SIEGE CANNON", "02 BOILER STACK", "03 MANUFACTURING BAY", "04 PISTON TURRET"]
    for i, mod in enumerate(modules):
        bx = Inches(0.6) + i * (col_w + col_gap)
        m_box = slide2.shapes.add_shape(MSO_SHAPE.RECTANGLE, bx, bot_y, col_w, bot_h)
        m_box.fill.solid()
        m_box.fill.fore_color.rgb = c_panel_bg
        m_box.line.color.rgb = c_brass
        m_box.line.width = Pt(1)
        mp = m_box.text_frame.paragraphs[0]
        mp.text = f"{mod}\nStandard Armament Module"
        mp.font.size = Pt(11)
        mp.font.color.rgb = c_gunmetal
        mp.font.bold = True
        mp.alignment = PP_ALIGN.CENTER
        
    prs.save(output_path)
    print(f"[OK] Generated Forge PowerPoint Template: {output_path} ({os.path.getsize(output_path)} bytes)")

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(__file__), "forge_template.pptx")
    create_forge_template(out)
