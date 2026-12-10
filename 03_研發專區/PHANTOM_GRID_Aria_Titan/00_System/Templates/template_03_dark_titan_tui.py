"""
PHANToM GRID :: TEMPLATE-03 :: 華爾街暗黑雙卡與眉頭導引旗艦模板
(Wall Street Dark Titan TUI & Eyebrow Kicker HUD with Active Speech Breathing Pulse)

官方立憲版本: v1.0.0
最高裁決: Supreme Sovereign Jack Hu (霸丸哥) 親裁立憲定板
管轄單位: 第三辦公室 (小馬指揮官 ✕ 先鋒官小開) ✕ 指揮所海關總署 (指揮官小米)

特徵總覽:
1. 上部 (Top): 左徽章 27pt 粗體紫框、眉頭導引電光青 16pt 粗體、主標題 48pt 滿血純白粗體、黃金掃描進度線
2. 中部 (Mid): 雙卡平衡佈局 (利用率 85%)、卡片大標 28pt、條目標題 35pt 粗體 (加8)、條目說明 25pt 常規體 (加5)、步進 122px 消滅死黑空洞、播報條目 60Hz 呼吸跳動高亮 (Active Speech Breathing Pulse)
3. 下部 (Bot): 發言人銘牌底色動態 100% 填滿 (tag_w + 36px)、純白字幕 36pt 粗體、底部 >= 105px Title Safe Area 避雷帶
"""

import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 1920, 1080
FPS = 60

# Palette
BG_COLOR = (10, 14, 20)           # Deep Obsidian
CARD_BG = (17, 24, 39)            # Slate Panel
CARD_BORDER = (56, 189, 248)      # Tech Cyan
CYAN_ACCENT = (56, 189, 248)
GOLD_ACCENT = (250, 204, 21)      # Neon Amber
GREEN_ACCENT = (52, 211, 153)     # Emerald
PURPLE_ACCENT = (192, 132, 252)   # Violet
RED_ACCENT = (248, 113, 113)      # Alert Red
TEXT_WHITE = (248, 250, 252)
TEXT_MUTED = (160, 175, 195)      # Clean slate text


def get_fonts():
    try:
        font_title_48 = ImageFont.truetype("arialbd.ttf", 48)
        font_badge_left = ImageFont.truetype("arialbd.ttf", 27)
        font_blue_16 = ImageFont.truetype("arialbd.ttf", 16)
        font_card_h2 = ImageFont.truetype("arialbd.ttf", 28)
        font_item_title = ImageFont.truetype("arialbd.ttf", 35) # +8pt
        font_item_body = ImageFont.truetype("arial.ttf", 25)    # +5pt
        font_sub_head = ImageFont.truetype("arialbd.ttf", 20)
        font_sub_text = ImageFont.truetype("arialbd.ttf", 36)
        return {
            "title_48": font_title_48,
            "badge_left": font_badge_left,
            "blue_16": font_blue_16,
            "card_h2": font_card_h2,
            "item_title": font_item_title,
            "item_body": font_item_body,
            "sub_head": font_sub_head,
            "sub_text": font_sub_text
        }
    except Exception:
        default = ImageFont.load_default()
        return {k: default for k in ["title_48", "badge_left", "blue_16", "card_h2", "item_title", "item_body", "sub_head", "sub_text"]}


def draw_section_top(draw, fonts, act_num: int, act_title: str, eyebrow_text: str, progress_ratio: float):
    """【上部】頂部橫幅區 (Height: 0 ~ 100px)"""
    h_height = 100
    draw.rectangle([0, 0, WIDTH, h_height], fill=(12, 16, 24))
    draw.line([(0, h_height), (WIDTH, h_height)], fill=CARD_BORDER, width=2)

    # 1. 左側橙字徽章 (27pt 粗體紫框)
    draw.rectangle([25, 14, 335, h_height - 14], fill=(20, 15, 30), outline=PURPLE_ACCENT, width=2)
    draw.text((35, (h_height - 30) // 2), f"ACT {act_num}/4 :: KIROWEEN", fill=GOLD_ACCENT, font=fonts["badge_left"])

    # 2. 眉頭電傳數據導引 (電光青 16pt 粗體無外框，坐落於主標題上方)
    clean_eyebrow = eyebrow_text.replace("✕", "//").replace("•", "//")
    draw.text((355, 10), clean_eyebrow, fill=CYAN_ACCENT, font=fonts["blue_16"])

    # 3. 主標題 (48pt 滿血白字粗體)
    clean_title = act_title.replace("✕", "//")
    draw.text((355, 36), clean_title, fill=TEXT_WHITE, font=fonts["title_48"])

    # 4. 黃金掃描進度條
    bar_w = int(WIDTH * progress_ratio)
    draw.line([(0, h_height + 2), (bar_w, h_height + 2)], fill=GOLD_ACCENT, width=4)


def draw_section_mid_dual_cards(draw, fonts, left_title: str, left_items: list, right_title: str, right_items: list, active_item_idx: int = -1, rel_time: float = 0.0):
    """
    【中部】中央雙卡區 (Height: 115 ~ 855px)
    配備播報條目 60Hz 呼吸跳動高亮 (Active Speech Breathing Pulse)
    """
    card_y = 115
    card_h = 735
    card_w = (WIDTH - 120 - 40) // 2

    # 計算呼吸律動因子 (0.0 ~ 1.0)
    pulse = 0.5 + 0.5 * math.sin(rel_time * 6.0)

    # -----------------
    # 左卡 (Left Card)
    # -----------------
    draw.rectangle([60, card_y, 60 + card_w, card_y + card_h], fill=CARD_BG, outline=RED_ACCENT, width=2)
    draw.rectangle([80, card_y + 15, 80 + card_w - 40, card_y + 68], fill=(30, 15, 20), outline=RED_ACCENT, width=1)
    draw.text((100, card_y + 25), left_title, fill=RED_ACCENT, font=fonts["card_h2"])

    iy = card_y + 105
    for idx, (h, d) in enumerate(left_items):
        is_active = (active_item_idx == idx)
        clean_h = h.lstrip("• ")
        if is_active:
            # 呼吸跳動: 亮金呼吸高光
            r = int(250 + (255 - 250) * pulse)
            g = int(204 + (245 - 204) * pulse)
            b = int(21 + (140 - 21) * pulse)
            title_color = (r, g, b)
            # 純幾何箭頭指標 (0% Mojibake)
            tri_y = iy + 8
            draw.polygon([(68, tri_y), (82, tri_y + 10), (68, tri_y + 20)], fill=(r, g, b))
            # 呼吸下劃光線
            h_w = fonts["item_title"].getbbox(clean_h)[2] - fonts["item_title"].getbbox(clean_h)[0]
            line_w = int(2 + 2 * pulse)
            draw.line([(90, iy + 44), (90 + h_w, iy + 44)], fill=(r, g, b), width=line_w)
            body_color = TEXT_WHITE
        else:
            title_color = GOLD_ACCENT
            draw.text((70, iy), "•", fill=GOLD_ACCENT, font=fonts["item_title"])
            body_color = TEXT_MUTED

        draw.text((90, iy), clean_h, fill=title_color, font=fonts["item_title"])
        draw.text((90, iy + 46), d, fill=body_color, font=fonts["item_body"])
        iy += 122

    # -----------------
    # 右卡 (Right Card)
    # -----------------
    rx = 60 + card_w + 40
    draw.rectangle([rx, card_y, rx + card_w, card_y + card_h], fill=CARD_BG, outline=GREEN_ACCENT, width=2)
    draw.rectangle([rx + 20, card_y + 15, rx + card_w - 20, card_y + 68], fill=(15, 30, 25), outline=GREEN_ACCENT, width=1)
    draw.text((rx + 40, card_y + 25), right_title, fill=GREEN_ACCENT, font=fonts["card_h2"])

    iy = card_y + 105
    for idx, (h, d) in enumerate(right_items):
        is_active = (active_item_idx == (idx + len(left_items)))
        clean_h = h.lstrip("• ")
        if is_active:
            # 呼吸跳動: 電光青呼吸高光
            r = int(56 + (160 - 56) * pulse)
            g = int(189 + (240 - 189) * pulse)
            b = int(248 + (255 - 248) * pulse)
            title_color = (r, g, b)
            tri_y = iy + 8
            draw.polygon([(rx + 10, tri_y), (rx + 24, tri_y + 10), (rx + 10, tri_y + 20)], fill=(r, g, b))
            h_w = fonts["item_title"].getbbox(clean_h)[2] - fonts["item_title"].getbbox(clean_h)[0]
            line_w = int(2 + 2 * pulse)
            draw.line([(rx + 30, iy + 44), (rx + 30 + h_w, iy + 44)], fill=(r, g, b), width=line_w)
            body_color = TEXT_WHITE
        else:
            title_color = CYAN_ACCENT
            draw.text((rx + 10, iy), "•", fill=CYAN_ACCENT, font=fonts["item_title"])
            body_color = TEXT_MUTED

        draw.text((rx + 30, iy), clean_h, fill=title_color, font=fonts["item_title"])
        draw.text((rx + 30, iy + 46), d, fill=body_color, font=fonts["item_body"])
        iy += 122


def draw_section_bot_subtitle(draw, fonts, speaker_tag: str, subtitle_text: str):
    """【下部】底部字幕儀表區 (Height: 875 ~ 1080px)"""
    box_top = 875
    box_bottom = 975
    draw.rectangle([60, box_top, WIDTH - 60, box_bottom], fill=(15, 20, 30), outline=CYAN_ACCENT, width=2)

    # 動態 100% 填滿黃金銘牌
    tag_w = fonts["sub_head"].getbbox(speaker_tag)[2] - fonts["sub_head"].getbbox(speaker_tag)[0]
    draw.rectangle([80, box_top - 18, 80 + tag_w + 36, box_top + 18], fill=GOLD_ACCENT, outline=None)
    draw.text((98, box_top - 14), speaker_tag, fill=(10, 14, 20), font=fonts["sub_head"])

    # 36pt 純白字幕
    draw.text((100, box_top + 30), subtitle_text, fill=TEXT_WHITE, font=fonts["sub_text"])
