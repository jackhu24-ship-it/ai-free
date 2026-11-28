"""
PHANToM Grid - PG-MOD-31-DYNAMIC-DIAGRAM :: Sovereign Showcase Generator
Generates: phantom_tri_brain_dynamic_flow.html
Features:
1. 60 FPS Electric Particle Flow Topology (Ingress -> Tri-Brain -> ASIL-D -> 7" HUD)
2. Interactive 3D Cake Token Pie Chart (Pop-out slices, Cost breakdown, $0 vs Paid)
3. 2.5D Isometric Architecture Cards with hover elevation and click telemetry
4. Pure Self-Contained HTML5/SVG/Canvas (Zero External CDN Dependencies)
"""

import os
from pathlib import Path


def generate_tri_brain_showcase_html() -> str:
    html_content = """<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>PHANToM GRID :: 三大腦全域立體流動戰情圖 (3D DYNAMIC TOPOLOGY)</title>
<style>
  :root {
    --bg: #070B14;
    --panel: #111827;
    --panel-border: #1F2937;
    --cyan: #38BDF8;
    --emerald: #10B981;
    --amber: #F59E0B;
    --crimson: #EF4444;
    --purple: #A855F7;
    --ink: #FFFFFF;
    --muted: #94A3B8;
    --font-mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    background: var(--bg);
    color: var(--ink);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
    overflow-x: hidden;
    min-height: 100vh;
    display: flex;
    flex-direction: column;
  }

  /* Header Bar */
  .top-nav {
    background: rgba(17, 24, 39, 0.85);
    backdrop-filter: blur(12px);
    border-bottom: 1px solid var(--panel-border);
    padding: 12px 24px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    position: sticky;
    top: 0;
    z-index: 100;
  }
  .brand-title {
    display: flex;
    align-items: center;
    gap: 12px;
  }
  .brand-title h1 {
    font-size: 18px;
    font-weight: 900;
    letter-spacing: 0.5px;
    background: linear-gradient(90deg, #38BDF8 0%, #10B981 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
  }
  .badge-tag {
    font-family: var(--font-mono);
    font-size: 11px;
    font-weight: 800;
    padding: 3px 8px;
    border-radius: 4px;
    background: rgba(56, 189, 248, 0.15);
    border: 1px solid var(--cyan);
    color: var(--cyan);
  }
  .nav-controls {
    display: flex;
    gap: 10px;
    align-items: center;
  }
  .btn-nav {
    font-size: 12px;
    font-weight: 700;
    padding: 6px 12px;
    background: #1F2937;
    border: 1px solid #374151;
    color: var(--ink);
    border-radius: 6px;
    cursor: pointer;
    transition: all 0.2s;
  }
  .btn-nav:hover { background: #374151; border-color: var(--cyan); }
  .btn-nav.active { background: rgba(56, 189, 248, 0.2); border-color: var(--cyan); color: var(--cyan); }

  /* Main Workspace */
  .canvas-container {
    position: relative;
    flex: 1;
    display: flex;
    justify-content: center;
    align-items: center;
    padding: 30px 20px;
    min-height: calc(100vh - 65px);
    overflow: auto;
  }

  /* Background Grid Effect */
  .grid-bg {
    position: absolute;
    inset: 0;
    background-image:
      linear-gradient(to right, rgba(31, 41, 55, 0.3) 1px, transparent 1px),
      linear-gradient(to bottom, rgba(31, 41, 55, 0.3) 1px, transparent 1px);
    background-size: 40px 40px;
    pointer-events: none;
  }

  /* SVG & Canvas Overlay for Dynamic Particle Flow */
  #flow-canvas {
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    pointer-events: none;
    z-index: 5;
  }

  /* 2.5D Isometric Stage Layout */
  .diagram-stage {
    position: relative;
    z-index: 10;
    display: flex;
    gap: 40px;
    align-items: center;
    max-width: 1400px;
    margin: 0 auto;
  }

  /* Topology Columns */
  .column {
    display: flex;
    flex-direction: column;
    gap: 24px;
    min-width: 260px;
  }

  /* 2.5D Interactive Node Card */
  .node-card {
    background: rgba(17, 24, 39, 0.85);
    backdrop-filter: blur(8px);
    border: 1.5px solid var(--panel-border);
    border-radius: 10px;
    padding: 16px;
    cursor: pointer;
    transition: all 0.28s cubic-bezier(0.16, 1, 0.3, 1);
    position: relative;
    user-select: none;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.4);
  }
  .node-card:hover {
    transform: translateY(-6px) scale(1.02);
    box-shadow: 0 12px 30px rgba(56, 189, 248, 0.25);
    border-color: var(--cyan);
  }
  .node-card.active-pulse {
    border-color: var(--emerald);
    box-shadow: 0 0 20px rgba(16, 185, 129, 0.35);
  }
  .node-card.paid-gate {
    border-color: var(--amber);
  }
  .node-card.paid-gate:hover {
    box-shadow: 0 12px 30px rgba(245, 158, 11, 0.3);
    border-color: var(--amber);
  }

  .node-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 8px;
  }
  .node-id {
    font-family: var(--font-mono);
    font-size: 11px;
    font-weight: 800;
    color: var(--muted);
  }
  .node-pill {
    font-family: var(--font-mono);
    font-size: 10px;
    font-weight: 800;
    padding: 2px 6px;
    border-radius: 4px;
  }
  .pill-green { background: rgba(16, 185, 129, 0.2); color: var(--emerald); border: 1px solid var(--emerald); }
  .pill-cyan { background: rgba(56, 189, 248, 0.2); color: var(--cyan); border: 1px solid var(--cyan); }
  .pill-amber { background: rgba(245, 158, 11, 0.2); color: var(--amber); border: 1px solid var(--amber); }

  .node-title {
    font-size: 15px;
    font-weight: 800;
    color: #FFFFFF;
    margin-bottom: 6px;
    display: flex;
    align-items: center;
    gap: 6px;
  }
  .node-desc {
    font-size: 12px;
    color: var(--muted);
    line-height: 1.4;
    margin-bottom: 10px;
  }
  .node-meta {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-top: 8px;
    border-top: 1px solid rgba(255, 255, 255, 0.08);
    font-family: var(--font-mono);
    font-size: 11px;
    font-weight: 700;
  }

  /* 3D Cake Token Breakdown Dock (Top-Right Floating Panel) */
  .cake-dock {
    position: fixed;
    top: 75px;
    right: 24px;
    background: rgba(15, 23, 42, 0.9);
    backdrop-filter: blur(16px);
    border: 1.5px solid var(--panel-border);
    border-radius: 12px;
    padding: 16px;
    width: 320px;
    z-index: 90;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.5);
    transition: all 0.3s ease;
  }
  .cake-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 12px;
  }
  .cake-header h3 { font-size: 14px; font-weight: 900; color: var(--cyan); }

  /* 3D Cake Visualizer (SVG Isometric Cylinder) */
  .cake-svg-wrap {
    width: 100%;
    height: 170px;
    display: flex;
    justify-content: center;
    align-items: center;
  }
  .cake-slice {
    cursor: pointer;
    transition: transform 0.25s cubic-bezier(0.16, 1, 0.3, 1), filter 0.25s;
  }
  .cake-slice:hover {
    transform: translateY(-8px) scale(1.04);
    filter: brightness(1.25);
  }

  .cake-legend {
    display: flex;
    flex-direction: column;
    gap: 6px;
    margin-top: 10px;
  }
  .legend-row {
    display: flex;
    justify-content: space-between;
    font-size: 12px;
    padding: 4px 6px;
    border-radius: 4px;
    cursor: pointer;
  }
  .legend-row:hover { background: rgba(255, 255, 255, 0.06); }
  .legend-color { width: 10px; height: 10px; border-radius: 2px; display: inline-block; margin-right: 6px; }

  /* Telemetry Drawer Modal */
  .drawer {
    position: fixed;
    bottom: -400px;
    left: 50%;
    transform: translateX(-50%);
    width: 90%;
    max-width: 820px;
    background: #111827;
    border: 2px solid var(--cyan);
    border-radius: 12px 12px 0 0;
    padding: 20px 24px;
    z-index: 200;
    box-shadow: 0 -10px 40px rgba(0, 0, 0, 0.7);
    transition: bottom 0.35s cubic-bezier(0.16, 1, 0.3, 1);
  }
  .drawer.open { bottom: 0; }
  .drawer-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 12px;
  }
  .drawer-close {
    cursor: pointer;
    font-size: 20px;
    font-weight: 900;
    color: var(--muted);
  }
  .drawer-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 12px;
    margin-top: 14px;
  }
  .drawer-card {
    background: #0B0F19;
    border: 1px solid var(--panel-border);
    padding: 10px;
    border-radius: 6px;
  }
  .drawer-card-label { font-size: 11px; color: var(--muted); margin-bottom: 4px; font-family: var(--font-mono); }
  .drawer-card-val { font-size: 16px; font-weight: 800; color: #FFFFFF; font-family: var(--font-mono); }
</style>
</head>
<body>

  <!-- Top Navigation -->
  <header class="top-nav">
    <div class="brand-title">
      <h1>PHANToM GRID :: 三大腦全域立體流動戰情圖</h1>
      <span class="badge-tag">PG-MOD-31-DYNAMIC-DIAGRAM</span>
      <span class="badge-tag" style="border-color:var(--emerald);color:var(--emerald);">60 FPS LIVE</span>
    </div>
    <div class="nav-controls">
      <button class="btn-nav active" id="btn-toggle-particles" onclick="toggleParticles()">⚡ 粒子通電: 運行中</button>
      <button class="btn-nav" onclick="resetView()">🔄 重設視角</button>
      <button class="btn-nav" onclick="openHUD()">📱 開啟 7 吋看板 (:9091)</button>
    </div>
  </header>

  <!-- Main Canvas Workspace -->
  <main class="canvas-container">
    <div class="grid-bg"></div>
    <canvas id="flow-canvas"></canvas>

    <!-- 2.5D Isometric Topology Stage -->
    <div class="diagram-stage" id="topology-stage">

      <!-- Column 1: Ingress & Gate -->
      <div class="column">
        <!-- Node 1: Ingress -->
        <div class="node-card" id="node-ingress" onclick="inspectNode('ingress')">
          <div class="node-header">
            <span class="node-id">01 // INGRESS</span>
            <span class="node-pill pill-cyan">AIRLOCK</span>
          </div>
          <div class="node-title">🛡️ 數據與指令防禦隔離門</div>
          <div class="node-desc">嚴格分離 Prompt 文本與純指令，100% Pure ASCII，抵禦注入。</div>
          <div class="node-meta">
            <span>吞吐預算</span>
            <span style="color:var(--cyan);">&lt; 64 MB RAM</span>
          </div>
        </div>

        <!-- Node 2: 8% Sovereign Gate -->
        <div class="node-card" id="node-hitl" onclick="inspectNode('hitl')">
          <div class="node-header">
            <span class="node-id">02 // SOVEREIGN GATE</span>
            <span class="node-pill pill-amber">8% HITL</span>
          </div>
          <div class="node-title">👩‍💼 小米正任指揮官終審門禁</div>
          <div class="node-desc">92% 自主巡航，僅在信心度 &lt; 0.88 觸發統帥物理放行。</div>
          <div class="node-meta">
            <span>仲裁閘門</span>
            <span style="color:var(--amber);">8% 統帥終審</span>
          </div>
        </div>
      </div>

      <!-- Column 2: Tri-Brain Sovereign Matrix -->
      <div class="column" style="min-width:320px;">
        <div style="text-align:center;font-size:12px;font-weight:900;color:var(--cyan);letter-spacing:1px;font-family:var(--font-mono);margin-bottom:-10px;">
          ▼ 三大腦主權仲裁調度矩陣 (TRI-BRAIN CORE) ▼
        </div>

        <!-- Brain 1: Rust SRAM -->
        <div class="node-card active-pulse" id="node-brain-1" onclick="inspectNode('brain_1')">
          <div class="node-header">
            <span class="node-id">BRAIN 1 // RUST KERNEL</span>
            <span class="node-pill pill-green">$0 FREE</span>
          </div>
          <div class="node-title">⚡ Rust 微秒微內核 (Muscle)</div>
          <div class="node-desc">SRAM 內存零拷貝運算、SIMD 向量加速、極限物理反射。</div>
          <div class="node-meta">
            <span>確定性延遲</span>
            <span style="color:var(--emerald);">&le; 1.85 &mu;s / op</span>
          </div>
        </div>

        <!-- Brain 2: Ollama Local -->
        <div class="node-card" id="node-brain-2" onclick="inspectNode('brain_2')">
          <div class="node-header">
            <span class="node-id">BRAIN 2 // OLLAMA SANDBOX</span>
            <span class="node-pill pill-green">$0 FREE</span>
          </div>
          <div class="node-title">👁️ Ollama 本地私有腦 (Vision)</div>
          <div class="node-desc">離線視覺解析、圖面識讀與自然語言對話，機敏資料 0 洩漏。</div>
          <div class="node-meta">
            <span>運算狀態</span>
            <span style="color:var(--cyan);">離線沙盒 • $0</span>
          </div>
        </div>

        <!-- Brain 4: Free Cloud SSOT (Primary Active) -->
        <div class="node-card active-pulse" id="node-brain-4" onclick="inspectNode('brain_4')">
          <div class="node-header">
            <span class="node-id">BRAIN 4 // CLOUD SSOT</span>
            <span class="node-pill pill-cyan">ACTIVE #1</span>
          </div>
          <div class="node-title">🧠 Gemini 2.5 雲端戰略大腦</div>
          <div class="node-desc">白皮書因果推演、跨模組四圖一表架構立憲，雙向同步真理。</div>
          <div class="node-meta">
            <span>戰略成本</span>
            <span style="color:var(--emerald);">$0 零成本滿血</span>
          </div>
        </div>

        <!-- Brain 5: Paid Commercial Token -->
        <div class="node-card paid-gate" id="node-brain-5" onclick="inspectNode('brain_5')">
          <div class="node-header">
            <span class="node-id">BRAIN 5 // PAID COMMERCIAL</span>
            <span class="node-pill pill-amber">RULE 174</span>
          </div>
          <div class="node-title">💳 商業付費 Token (Sovereign)</div>
          <div class="node-desc">統帥專屬下令授權門禁，高階複雜打靶，嚴格防死鎖回切。</div>
          <div class="node-meta">
            <span>今日消耗</span>
            <span style="color:var(--amber);">1 / 20 次 ($0.05)</span>
          </div>
        </div>
      </div>

      <!-- Column 3: Safety Breaker & Memory Purge -->
      <div class="column">
        <!-- Node 3: VRAM Breaker -->
        <div class="node-card" id="node-breaker" onclick="inspectNode('breaker')">
          <div class="node-header">
            <span class="node-id">03 // HARDWARE BREAKER</span>
            <span class="node-pill pill-amber">ASIL-D</span>
          </div>
          <div class="node-title">🚨 50GB 顯存硬熔斷 (E-STOP)</div>
          <div class="node-desc">硬體級顯存安全圍欄，48GB 預警，50GB 微秒強制切斷清退。</div>
          <div class="node-meta">
            <span>安全紅線</span>
            <span style="color:var(--amber);">50.0 GB 硬熔斷</span>
          </div>
        </div>

        <!-- Node 4: 2-Pass ZDR -->
        <div class="node-card active-pulse" id="node-zdr" onclick="inspectNode('zdr')">
          <div class="node-header">
            <span class="node-id">04 // MEMORY PURGE</span>
            <span class="node-pill pill-green">0.00 MB</span>
          </div>
          <div class="node-title">🛡️ 2-Pass ZDR 物理銷毀閘道</div>
          <div class="node-desc">0xAA -> 0x00 物理覆寫，會話結束零殘留，核發 WORM 憑證。</div>
          <div class="node-meta">
            <span>殘留指標</span>
            <span style="color:var(--emerald);">0.00 MB (100% 滅跡)</span>
          </div>
        </div>
      </div>

      <!-- Column 4: Sovereign HUD & WORM Vault -->
      <div class="column">
        <!-- Node 5: 7-Inch HUD -->
        <div class="node-card active-pulse" id="node-hud" onclick="inspectNode('hud')">
          <div class="node-header">
            <span class="node-id">05 // WAR ROOM HUD</span>
            <span class="node-pill pill-cyan">PORT 9091</span>
          </div>
          <div class="node-title">📱 7 吋戰情動態觸控看板</div>
          <div class="node-desc">三腦動態光標雷達、真人語音播報、ShakeFix 5階段即時波。</div>
          <div class="node-meta">
            <span>螢幕幀率</span>
            <span style="color:var(--cyan);">60 FPS Canvas</span>
          </div>
        </div>

        <!-- Node 6: WORM Vault -->
        <div class="node-card" id="node-worm" onclick="inspectNode('worm')">
          <div class="node-header">
            <span class="node-id">06 // AUDIT VAULT</span>
            <span class="node-pill pill-green">WORM</span>
          </div>
          <div class="node-title">📜 密碼學存證與母庫雙簽</div>
          <div class="node-desc">SHA-256 數位不可篡改印章，G 槽 SSOT 母庫原子同步。</div>
          <div class="node-meta">
            <span>防偽憑證</span>
            <span style="color:var(--emerald);">WORM-SEALED</span>
          </div>
        </div>
      </div>

    </div>
  </main>

  <!-- 3D Cake Token Breakdown Dock (Top Right) -->
  <aside class="cake-dock">
    <div class="cake-header">
      <h3>🎂 3D 立體 Token 消耗比例 (TOKEN CAKE)</h3>
      <span class="badge-tag">$0 零成本優先</span>
    </div>
    <div class="cake-svg-wrap">
      <!-- 2.5D Isometric Cake SVG -->
      <svg width="240" height="150" viewBox="0 0 240 150">
        <defs>
          <linearGradient id="grad-cloud" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stop-color="#38BDF8"/>
            <stop offset="100%" stop-color="#0284C7"/>
          </linearGradient>
          <linearGradient id="grad-rust" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stop-color="#10B981"/>
            <stop offset="100%" stop-color="#047857"/>
          </linearGradient>
          <linearGradient id="grad-ollama" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stop-color="#A855F7"/>
            <stop offset="100%" stop-color="#7E22CE"/>
          </linearGradient>
          <linearGradient id="grad-paid" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stop-color="#F59E0B"/>
            <stop offset="100%" stop-color="#B45309"/>
          </linearGradient>
        </defs>

        <!-- Base Pedestal Ring -->
        <ellipse cx="120" cy="115" rx="90" ry="25" fill="#0B132B" stroke="#1E293B" stroke-width="2"/>

        <!-- 3D Cake Cylindrical Slices -->
        <!-- Slice 1: Free Cloud 82% (Front Major) -->
        <g class="cake-slice" onclick="alert('Brain 4: Free Cloud Token (82% 消耗占比 • $0 零成本)')">
          <!-- Cylinder side -->
          <path d="M 35 85 A 85 24 0 0 0 205 85 L 205 105 A 85 24 0 0 1 35 105 Z" fill="#0369A1"/>
          <!-- Cylinder top -->
          <ellipse cx="120" cy="85" rx="85" ry="24" fill="url(#grad-cloud)"/>
        </g>

        <!-- Slice 2: Rust SRAM 12% (Cutout Wedge Pop-out) -->
        <g class="cake-slice" transform="translate(18, -12)" onclick="alert('Brain 1: Rust SRAM 微內核 (12% 算子調用 • $0 零成本 • <=1.85us)')">
          <path d="M 120 85 L 180 72 A 85 24 0 0 1 200 88 Z" fill="url(#grad-rust)"/>
          <path d="M 180 72 L 180 92 A 85 24 0 0 1 200 108 L 200 88 Z" fill="#065F46"/>
        </g>

        <!-- Center Glowing Core -->
        <ellipse cx="120" cy="85" rx="20" ry="6" fill="#FFFFFF" opacity="0.6"/>
      </svg>
    </div>
    <div class="cake-legend">
      <div class="legend-row" onclick="inspectNode('brain_4')">
        <span><span class="legend-color" style="background:var(--cyan);"></span>Brain 4: Free Cloud</span>
        <strong style="color:var(--cyan);">82% ($0)</strong>
      </div>
      <div class="legend-row" onclick="inspectNode('brain_1')">
        <span><span class="legend-color" style="background:var(--emerald);"></span>Brain 1: Rust SRAM</span>
        <strong style="color:var(--emerald);">12% ($0)</strong>
      </div>
      <div class="legend-row" onclick="inspectNode('brain_2')">
        <span><span class="legend-color" style="background:var(--purple);"></span>Brain 2: Ollama Local</span>
        <strong style="color:var(--purple);">5% ($0)</strong>
      </div>
      <div class="legend-row" onclick="inspectNode('brain_5')">
        <span><span class="legend-color" style="background:var(--amber);"></span>Brain 5: Paid Cloud</span>
        <strong style="color:var(--amber);">1% (Sovereign Gate)</strong>
      </div>
    </div>
  </aside>

  <!-- Interactive Telemetry Drawer -->
  <div class="drawer" id="telemetry-drawer">
    <div class="drawer-header">
      <h2 id="drawer-title" style="font-size:18px;color:var(--cyan);font-weight:900;">節點詳細遙測</h2>
      <span class="drawer-close" onclick="closeDrawer()">&times;</span>
    </div>
    <p id="drawer-desc" style="font-size:13px;color:var(--muted);line-height:1.5;">節點描述與規格保證</p>
    <div class="drawer-grid">
      <div class="drawer-card">
        <div class="drawer-card-label">硬體延遲預算</div>
        <div class="drawer-card-val" id="drawer-lat" style="color:var(--emerald);">&le; 1.85 &mu;s</div>
      </div>
      <div class="drawer-card">
        <div class="drawer-card-label">VRAM 記憶體安全</div>
        <div class="drawer-card-val" id="drawer-vram" style="color:var(--cyan);">0 MB (Zero-Copy)</div>
      </div>
      <div class="drawer-card">
        <div class="drawer-card-label">ASIL-D 阻尼防衛</div>
        <div class="drawer-card-val" id="drawer-damp" style="color:var(--amber);">1.35x 剛性幾何</div>
      </div>
      <div class="drawer-card">
        <div class="drawer-card-label">ZDR 物理清零</div>
        <div class="drawer-card-val" id="drawer-zdr" style="color:var(--emerald);">0.00 MB PASS</div>
      </div>
    </div>
  </div>

<script>
  let particlesEnabled = true;
  const canvas = document.getElementById('flow-canvas');
  const ctx = canvas.getContext('2d');

  function resizeCanvas() {
    canvas.width = window.innerWidth;
    canvas.height = window.innerHeight;
  }
  window.addEventListener('resize', resizeCanvas);
  resizeCanvas();

  // Particle Flow Connections Definition
  const nodes = [
    { id: 'node-ingress', target: 'node-hitl', color: '#38BDF8' },
    { id: 'node-hitl', target: 'node-brain-4', color: '#38BDF8' },
    { id: 'node-hitl', target: 'node-brain-1', color: '#10B981' },
    { id: 'node-hitl', target: 'node-brain-2', color: '#A855F7' },
    { id: 'node-hitl', target: 'node-brain-5', color: '#F59E0B' },
    { id: 'node-brain-4', target: 'node-breaker', color: '#38BDF8' },
    { id: 'node-brain-1', target: 'node-breaker', color: '#10B981' },
    { id: 'node-brain-5', target: 'node-breaker', color: '#F59E0B' },
    { id: 'node-breaker', target: 'node-zdr', color: '#F59E0B' },
    { id: 'node-zdr', target: 'node-hud', color: '#10B981' },
    { id: 'node-hud', target: 'node-worm', color: '#10B981' }
  ];

  // Particle Animation System
  class Particle {
    constructor(sourceId, targetId, color) {
      this.sourceId = sourceId;
      this.targetId = targetId;
      this.color = color;
      this.progress = Math.random();
      this.speed = 0.004 + Math.random() * 0.004;
    }

    update() {
      this.progress += this.speed;
      if (this.progress > 1) this.progress = 0;
    }

    draw(ctx) {
      const sEl = document.getElementById(this.sourceId);
      const tEl = document.getElementById(this.targetId);
      if (!sEl || !tEl) return;

      const sRect = sEl.getBoundingClientRect();
      const tRect = tEl.getBoundingClientRect();

      const x1 = sRect.right;
      const y1 = sRect.top + sRect.height / 2;
      const x2 = tRect.left;
      const y2 = tRect.top + tRect.height / 2;

      // Draw Connection Wire
      ctx.strokeStyle = 'rgba(31, 41, 55, 0.45)';
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      const cpX = (x1 + x2) / 2;
      ctx.moveTo(x1, y1);
      ctx.bezierCurveTo(cpX, y1, cpX, y2, x2, y2);
      ctx.stroke();

      // Cubic Bezier interpolation
      const t = this.progress;
      const inv = 1 - t;
      const px = inv*inv*inv * x1 + 3*inv*inv*t * cpX + 3*inv*t*t * cpX + t*t*t * x2;
      const py = inv*inv*inv * y1 + 3*inv*inv*t * y1 + 3*inv*t*t * y2 + t*t*t * y2;

      // Draw Glowing Particle
      ctx.shadowBlur = 10;
      ctx.shadowColor = this.color;
      ctx.fillStyle = this.color;
      ctx.beginPath();
      ctx.arc(px, py, 3.5, 0, Math.PI * 2);
      ctx.fill();
      ctx.shadowBlur = 0;
    }
  }

  const particleList = [];
  nodes.forEach(conn => {
    for (let i = 0; i < 4; i++) {
      particleList.push(new Particle(conn.id, conn.target, conn.color));
    }
  });

  // 60 FPS Render Loop
  function animate() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    if (particlesEnabled) {
      particleList.forEach(p => {
        p.update();
        p.draw(ctx);
      });
    }
    requestAnimationFrame(animate);
  }
  requestAnimationFrame(animate);

  function toggleParticles() {
    particlesEnabled = !particlesEnabled;
    const btn = document.getElementById('btn-toggle-particles');
    if (particlesEnabled) {
      btn.textContent = '⚡ 粒子通電: 運行中';
      btn.classList.add('active');
    } else {
      btn.textContent = '⏸️ 粒子通電: 已暫停';
      btn.classList.remove('active');
    }
  }

  function resetView() {
    window.scrollTo({ top: 0, left: 0, behavior: 'smooth' });
  }

  function openHUD() {
    window.open('http://127.0.0.1:9091/hud', '_blank');
  }

  const NODE_DETAILS = {
    ingress: {
      title: "🛡️ 01 // 數據與指令防禦隔離門 (Ingress Airlock)",
      desc: "徹底貫徹 LAW-ENG-09，將用戶輸入文字與核心執行指令在物理層面隔離，確保注入攻擊零穿透。",
      lat: "< 0.50 ms", vram: "0 MB", damp: "1.00x", zdr: "0.00 MB PASS"
    },
    hitl: {
      title: "👩‍💼 02 // 小米正任指揮官終審門禁 (8% HITL Gate)",
      desc: "92% 日常全自主星群閉環推演，僅在涉及高敏商業 Token、架構大改或置信度低於 0.88 時停靠等待統帥裁決。",
      lat: "8% 觸發", vram: "1.28 GB", damp: "1.35x 保護", zdr: "雙簽互鎖"
    },
    brain_1: {
      title: "⚡ Brain 1 // Rust 微秒微內核 (Muscle Core)",
      desc: "專職高頻物理張量算子、SRAM 內存零拷貝運算與極限壓測，確定性延遲 <= 1.85us，顯存零超載。",
      lat: "<= 1.14 us", vram: "0 MB (SRAM)", damp: "剛性阻尼", zdr: "2-Pass 0.00MB"
    },
    brain_2: {
      title: "👁️ Brain 2 // Ollama 本地私有腦 (Vision / Chat)",
      desc: "專職車載圖紙 OCR、機敏圖面解構與本地私有對話，絕不與 Rust 肌肉同時搶奪 GPU VRAM。",
      lat: "12.4 ms", vram: "4.2 GB", damp: "互斥清退", zdr: "keep_alive=0"
    },
    brain_4: {
      title: "🧠 Brain 4 // Gemini 2.5 雲端戰略大腦 (SSOT)",
      desc: "專職頂層戰略立憲、四圖一表架構白皮書與高維因果演繹，全軍第一優先預設啟動，維持 $0 零成本滿血運行。",
      lat: "240 ms", vram: "0 MB (雲端)", damp: "SSOT 雙向對齊", zdr: "WORM 存證"
    },
    brain_5: {
      title: "💳 Brain 5 // 商業付費 Token (Sovereign Gate)",
      desc: "全軍最高階戰略資產，受 Rule 174 統帥專屬下令門禁約束，任務完成主動宣告回切免費大腦與沙盒，杜絕死鎖揮霍。",
      lat: "180 ms", vram: "28.4 GB 峰值", damp: "硬熔斷防禦", zdr: "0.00 MB 清零"
    },
    breaker: {
      title: "🚨 03 // 50GB 顯存硬熔斷 (ASIL-D Hardware E-STOP)",
      desc: "ISO 26262 車規硬體看門狗，48GB 預警警報，50GB 微秒級硬熔斷接管 Safe-State，防止 GPU 宕機。",
      lat: "<= 10 us", vram: "50.0 GB 硬限", damp: "1.35x 熔斷", zdr: "即刻清零"
    },
    zdr: {
      title: "🛡️ 04 // 2-Pass ZDR 物理銷毀閘道 (0.00MB Residual)",
      desc: "會話結束前執行 0xAA -> 0x00 物理覆寫，核發 SHA-256 WORM 防偽收執，智財與機敏數據 100% 滅跡。",
      lat: "<= 2.1 ms", vram: "0.00 MB 殘留", damp: "DoD 5220.22-M", zdr: "WORM-VERIFIED"
    },
    hud: {
      title: "📱 05 // 7 吋主權戰情動態觸控看板 (Port 9091)",
      desc: "三腦動態光標雷達實裝，頂部跳動光標導引，60 FPS 雙軌示波器與真人語音播報，全天候動態巡航。",
      lat: "60 FPS LIVE", vram: "1.3 / 50 GB", damp: "7吋觸控優化", zdr: "即時連動"
    },
    worm: {
      title: "📜 06 // 密碼學存證與母庫雙簽 (WORM Audit Vault)",
      desc: "只寫一次、不可篡改之 SHA-256 數位鏈，並原子級雙向同步備份至 G 槽母庫真身，永不失憶。",
      lat: "即時簽發", vram: "安全備份", damp: "不可篡改", zdr: "SSOT 母庫"
    }
  };

  function inspectNode(key) {
    const data = NODE_DETAILS[key];
    if (!data) return;
    document.getElementById('drawer-title').textContent = data.title;
    document.getElementById('drawer-desc').textContent = data.desc;
    document.getElementById('drawer-lat').textContent = data.lat;
    document.getElementById('drawer-vram').textContent = data.vram;
    document.getElementById('drawer-damp').textContent = data.damp;
    document.getElementById('drawer-zdr').textContent = data.zdr;
    document.getElementById('telemetry-drawer').classList.add('open');
  }

  function closeDrawer() {
    document.getElementById('telemetry-drawer').classList.remove('open');
  }
</script>
</body>
</html>
"""
    return html_content


def save_showcase_artifacts() -> str:
    html_text = generate_tri_brain_showcase_html()
    base_dir = Path(__file__).resolve().parent.parent.parent
    output_path = base_dir / "static" / "phantom_tri_brain_dynamic_flow.html"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(html_text, encoding="utf-8")
    return str(output_path)


if __name__ == "__main__":
    p = save_showcase_artifacts()
    print(f"[+] 3D Dynamic Topology HTML Generated: {p}")
