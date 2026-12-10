# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Upgrade Drone BOM Panel to Symmetrical Smooth Foldable Drawer
Path: 05_商業展示專區/01_AI_具身與賽博無人機/web_studio/index.html
Provides [隱藏 ▶] and [💰 展開物料清單 (B)] with Keyboard 'B' shortcut.
"""
from pathlib import Path
import re

DRONE_HTML = Path(r"G:\我的雲端硬碟\260803_opencode\05_商業展示專區\01_AI_具身與賽博無人機\web_studio\index.html")

content = DRONE_HTML.read_text(encoding="utf-8")

# 1. 替換/升級 CSS
new_css = """/* 右側 BOM 物料清單面板 (支援平滑收折) */
        .bom-panel {
            position: absolute; top: 24px; right: 24px; width: 350px;
            background: rgba(15, 23, 42, 0.92); border: 1px solid rgba(52, 211, 153, 0.4);
            border-radius: 10px; padding: 22px; backdrop-filter: blur(18px);
            box-shadow: 0 16px 40px rgba(0, 0, 0, 0.85); z-index: 10; display: none;
            transition: transform 0.35s cubic-bezier(0.4, 0, 0.2, 1), opacity 0.35s ease;
        }
        .bom-panel.collapsed { transform: translateX(120%); opacity: 0; pointer-events: none; }

        .bom-close-btn {
            position: absolute; top: 12px; right: 12px;
            background: rgba(52, 211, 153, 0.15); border: 1px solid rgba(52, 211, 153, 0.4);
            color: #34d399; font-size: 13px; font-weight: bold; border-radius: 6px;
            padding: 3px 8px; cursor: pointer; transition: all 0.2s ease;
        }
        .bom-close-btn:hover { background: #34d399; color: #020617; }

        .bom-reopen-btn {
            position: absolute; top: 24px; right: 24px;
            background: rgba(15, 23, 42, 0.85); border: 1px solid rgba(52, 211, 153, 0.5);
            color: #34d399; padding: 8px 16px; border-radius: 8px; font-size: 13px; font-weight: 700;
            cursor: pointer; z-index: 10; backdrop-filter: blur(12px); box-shadow: 0 8px 24px rgba(0,0,0,0.6);
            display: none; transition: all 0.2s ease;
        }
        .bom-reopen-btn:hover { background: #34d399; color: #0f172a; transform: translateY(-2px); }
"""

content = re.sub(
    r'\.bom-panel\s*\{[^}]*\}',
    new_css,
    content
)

# 2. 加入召回按鈕
html_reopen = '<button class="bom-reopen-btn" id="bomReopenBtn" onclick="toggleBomFold()">💰 展開物料清單 (B)</button>'
if 'id="bomReopenBtn"' not in content:
    content = content.replace('<body>', '<body>\n    ' + html_reopen)

# 3. 在 bom-panel 頂部加入「隱藏 ▶」按鈕
old_bom_box = re.search(r'<div class="bom-panel" id="bomPanel">[\s\S]*?<div id="bomRows">', content)
if old_bom_box:
    new_bom_box = """<div class="bom-panel" id="bomPanel">
        <button class="bom-close-btn" onclick="toggleBomFold()" title="收起物料清單 (快捷鍵: B)">隱藏 ▶</button>
        <div class="bom-header">
            <span id="bomTitle">BOM 硬體物料清單</span>
            <span style="font-size:12px; color:#94a3b8; margin-right:60px;" id="bomScale">10k 量產: $530</span>
        </div>
        <div id="bomRows">"""
    content = content.replace(old_bom_box.group(0), new_bom_box)

# 4. 注入 JS 收折函數與按鍵 B 監聽
js_functions = """
        function toggleBomFold() {
            const panel = document.getElementById('bomPanel');
            const reopenBtn = document.getElementById('bomReopenBtn');
            if (panel.style.display !== 'block') {
                toggleBomExplode();
                return;
            }
            panel.classList.toggle('collapsed');
            reopenBtn.style.display = panel.classList.contains('collapsed') ? 'block' : 'none';
        }
"""
if 'function toggleBomFold()' not in content:
    content = content.replace('function toggleBomExplode() {', js_functions + '\n        function toggleBomExplode() {')

if "e.key === 'b' || e.key === 'B'" not in content:
    content = content.replace("if (e.key === 'h' || e.key === 'H') toggleHudPanel();", "if (e.key === 'h' || e.key === 'H') toggleHudPanel();\n            if (e.key === 'b' || e.key === 'B') toggleBomFold();")

content = content.replace("panel.style.display = 'block';", "panel.style.display = 'block'; panel.classList.remove('collapsed'); document.getElementById('bomReopenBtn').style.display = 'none';")
content = content.replace("panel.style.display = 'none';", "panel.style.display = 'none'; panel.classList.remove('collapsed'); document.getElementById('bomReopenBtn').style.display = 'none';")

DRONE_HTML.write_text(content, encoding="utf-8")
print("[✔] 無人機展廳 (01_AI_具身與賽博無人機) 升級完成：BOM 清單支援對稱【隱藏 ▶】收折與【💰 展開物料清單 (B)】召回！零遮擋！")