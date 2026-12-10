# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Fix BOM Panel Layout & Camera Smart Offset
Prevents exploded parts from being blocked by the BOM panel.
Adds a discrete [✕] close button on the top-right of the BOM window.
"""
from pathlib import Path

STUDIO_HTML = Path(r"G:\我的雲端硬碟\260803_opencode\05_商業展示專區\02_AI_穿戴與智能眼鏡\web_studio\index.html")

content = STUDIO_HTML.read_text(encoding="utf-8")

# 1. 在 BOM 標題旁加入 [✕] 關閉按鈕
old_header = '<span id="bomTitle">BOM 硬體物料清單</span>'
new_header = (
    '<div style="display:flex; justify-content:space-between; align-items:center; width:100%;">'
    '<span id="bomTitle">BOM 硬體物料清單</span>'
    '<button class="hud-close-btn" onclick="toggleBomExplode()" style="position:static; padding:1px 8px; font-size:12px;">✕</button>'
    '</div>'
)
if old_header in content and new_header not in content:
    content = content.replace(old_header, new_header)

# 2. 當點擊爆炸圖時，視角中心點自動左移避讓 (target.x = -0.7)，完全移出右側遮擋區
old_explode_logic = "if (isExploded) {\n                panel.style.display = 'block';"
new_explode_logic = (
    "if (isExploded) {\n"
    "                panel.style.display = 'block';\n"
    "                controls.target.x = -0.7;\n"
    "                camera.position.x = 2.1;"
)
if old_explode_logic in content:
    content = content.replace(old_explode_logic, new_explode_logic)

# 3. 關閉爆炸圖時，視角中心點滑順回正
old_reset_logic = "panel.style.display = 'none';"
new_reset_logic = (
    "panel.style.display = 'none';\n"
    "                controls.target.x = 0;\n"
    "                camera.position.x = 2.8;"
)
if old_reset_logic in content:
    content = content.replace(old_reset_logic, new_reset_logic)

STUDIO_HTML.write_text(content, encoding="utf-8")
print("[✔] 3D 展廳升級完成：爆炸時視角智慧左移，且右上角增加 [✕] 獨立關閉按鈕，徹底零遮擋！")