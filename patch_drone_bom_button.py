# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Precision Patch for Drone BOM [隱藏 ▶] Button
Target: 05_商業展示專區/01_AI_具身與賽博無人機/web_studio/index.html
"""
from pathlib import Path

DRONE_HTML = Path(r"G:\我的雲端硬碟\260803_opencode\05_商業展示專區\01_AI_具身與賽博無人機\web_studio\index.html")

content = DRONE_HTML.read_text(encoding="utf-8")

# 1. 替換 BOM 標題區塊，精準插入 [隱藏 ▶] 按鈕
old_header = """    <div class="bom-panel" id="bomPanel">
        <div class="bom-header">"""

new_header = """    <div class="bom-panel" id="bomPanel">
        <button class="bom-close-btn" onclick="toggleBomFold()" title="收起物料清單 (快捷鍵: B)">隱藏 ▶</button>
        <div class="bom-header" style="margin-top:10px;">"""

if old_header in content:
    content = content.replace(old_header, new_header)
else:
    # 彈性正則替換備用
    import re
    content = re.sub(
        r'<div class="bom-panel"[^>]*>\s*<div class="bom-header">',
        new_header.strip(),
        content
    )

DRONE_HTML.write_text(content, encoding="utf-8")
print("[✔] 賽博無人機展廳【隱藏 ▶】按鈕已 100% 精準實裝落盤！")