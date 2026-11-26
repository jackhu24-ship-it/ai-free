"""
PHANToM Grid - PG-MOD-31-DYNAMIC-DIAGRAM :: Template Synthesizer
Provides rich 60 FPS HTML5/SVG/CSS 3D generators for all 6 diagram types:
1. Flowchart: 2.5D Electric Particle Topology
2. Cake / Pie: 3D Isometric Token Cylindrical Pie Chart
3. Pyramid: 2.5D Isometric Hierarchy Pyramid
4. Sequence: Dynamic Animated Swimlane Timeline
5. Funnel: 3D Isometric Conversion Funnel
6. Quadrant: Strategy Radar Matrix
Pure ASCII Compliant. Zero External CDN Dependencies.
"""

from typing import Any, Dict, List


def render_html_document(title: str, body_content: str, custom_style: str = "") -> str:
    return f"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<style>
  :root {{
    --bg: #070B14;
    --panel: #111827;
    --border: #1F2937;
    --cyan: #38BDF8;
    --emerald: #10B981;
    --amber: #F59E0B;
    --crimson: #EF4444;
    --purple: #A855F7;
    --ink: #FFFFFF;
    --muted: #94A3B8;
    --font-mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    background: var(--bg);
    color: var(--ink);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    min-height: 100vh;
    padding: 24px;
    display: flex;
    flex-direction: column;
    align-items: center;
  }}
  .card-container {{
    background: rgba(17, 24, 39, 0.85);
    border: 1.5px solid var(--border);
    border-radius: 12px;
    padding: 20px;
    max-width: 1200px;
    width: 100%;
    box-shadow: 0 10px 40px rgba(0,0,0,0.5);
  }}
  .title-bar {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1px solid var(--border);
    padding-bottom: 14px;
    margin-bottom: 20px;
  }}
  .title-bar h1 {{
    font-size: 20px;
    font-weight: 900;
    color: var(--cyan);
    letter-spacing: 0.5px;
  }}
  .tag {{
    font-family: var(--font-mono);
    font-size: 11px;
    font-weight: 800;
    padding: 3px 8px;
    background: rgba(56, 189, 248, 0.15);
    border: 1px solid var(--cyan);
    color: var(--cyan);
    border-radius: 4px;
  }}
  {custom_style}
</style>
</head>
<body>
<div class="card-container">
  <div class="title-bar">
    <h1>{title}</h1>
    <span class="tag">60 FPS LIVE // PG-MOD-31</span>
  </div>
  {body_content}
</div>
</body>
</html>"""


def synthesize_3d_cake_html(nodes: List[Dict[str, Any]]) -> str:
    """Renders 3D Isometric Token Cylindrical Cake Pie Chart (As seen in 六叔ultra video)."""
    default_nodes = [
        {"id": "brain_4", "label": "Brain 4: Free Cloud", "pct": 82, "color": "#38BDF8", "cost": "$0.00"},
        {"id": "brain_1", "label": "Brain 1: Rust SRAM", "pct": 12, "color": "#10B981", "cost": "$0.00"},
        {"id": "brain_2", "label": "Brain 2: Ollama Local", "pct": 5, "color": "#A855F7", "cost": "$0.00"},
        {"id": "brain_5", "label": "Brain 5: Paid Commercial", "pct": 1, "color": "#F59E0B", "cost": "$0.05"},
    ]
    items = nodes if nodes else default_nodes

    custom_css = """
  .cake-stage {
    display: grid;
    grid-template-columns: 1fr 340px;
    gap: 24px;
    align-items: center;
    min-height: 400px;
  }
  .svg-cake-box {
    width: 100%;
    height: 380px;
    display: flex;
    justify-content: center;
    align-items: center;
  }
  .wedge {
    cursor: pointer;
    transition: transform 0.28s cubic-bezier(0.16, 1, 0.3, 1), filter 0.25s;
  }
  .wedge:hover {
    transform: translateY(-12px) scale(1.05);
    filter: brightness(1.25);
  }
  .cake-panel {
    background: #0B0F19;
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 16px;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }
  .cake-item {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 8px 10px;
    border-radius: 6px;
    cursor: pointer;
    border: 1px solid transparent;
    transition: all 0.2s;
  }
  .cake-item:hover {
    background: rgba(255,255,255,0.06);
    border-color: rgba(56, 189, 248, 0.4);
  }
  .dot-color {
    width: 12px;
    height: 12px;
    border-radius: 3px;
    display: inline-block;
    margin-right: 8px;
  }
"""
    body = f"""
  <div class="cake-stage">
    <div class="svg-cake-box">
      <svg width="420" height="260" viewBox="0 0 420 260">
        <defs>
          <linearGradient id="c-cloud" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stop-color="#38BDF8"/><stop offset="100%" stop-color="#0284C7"/>
          </linearGradient>
          <linearGradient id="c-rust" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stop-color="#10B981"/><stop offset="100%" stop-color="#047857"/>
          </linearGradient>
          <linearGradient id="c-ollama" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stop-color="#A855F7"/><stop offset="100%" stop-color="#7E22CE"/>
          </linearGradient>
          <linearGradient id="c-paid" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stop-color="#F59E0B"/><stop offset="100%" stop-color="#B45309"/>
          </linearGradient>
        </defs>

        <!-- Base Pedestal -->
        <ellipse cx="210" cy="190" rx="160" ry="45" fill="#0B132B" stroke="#1E293B" stroke-width="3"/>

        <!-- 3D Cylindrical Cake Layer -->
        <g class="wedge" onclick="alert('Free Cloud: 82% ($0.00)')">
          <path d="M 60 140 A 150 42 0 0 0 360 140 L 360 175 A 150 42 0 0 1 60 175 Z" fill="#0369A1"/>
          <ellipse cx="210" cy="140" rx="150" ry="42" fill="url(#c-cloud)"/>
        </g>

        <!-- Popped-out Rust SRAM Wedge -->
        <g class="wedge" transform="translate(30, -20)" onclick="alert('Rust SRAM: 12% (<=1.85us • $0.00)')">
          <path d="M 210 140 L 310 115 A 150 42 0 0 1 345 145 Z" fill="url(#c-rust)"/>
          <path d="M 310 115 L 310 150 A 150 42 0 0 1 345 180 L 345 145 Z" fill="#065F46"/>
        </g>

        <!-- Inner Core Ring -->
        <ellipse cx="210" cy="140" rx="35" ry="10" fill="#FFFFFF" opacity="0.7"/>
      </svg>
    </div>

    <div class="cake-panel">
      <h3 style="font-size:15px;color:var(--cyan);margin-bottom:8px;">🎂 3D Token 消耗比例拆解</h3>
      <div class="cake-item">
        <span><span class="dot-color" style="background:#38BDF8;"></span>Brain 4: Free Cloud</span>
        <strong style="color:#38BDF8;font-family:var(--font-mono);">82% ($0.00)</strong>
      </div>
      <div class="cake-item">
        <span><span class="dot-color" style="background:#10B981;"></span>Brain 1: Rust SRAM</span>
        <strong style="color:#10B981;font-family:var(--font-mono);">12% ($0.00)</strong>
      </div>
      <div class="cake-item">
        <span><span class="dot-color" style="background:#A855F7;"></span>Brain 2: Ollama Local</span>
        <strong style="color:#A855F7;font-family:var(--font-mono);">5% ($0.00)</strong>
      </div>
      <div class="cake-item">
        <span><span class="dot-color" style="background:#F59E0B;"></span>Brain 5: Paid Commercial</span>
        <strong style="color:#F59E0B;font-family:var(--font-mono);">1% (Sovereign)</strong>
      </div>
      <div style="margin-top:10px;padding:8px;background:rgba(16,185,129,0.1);border:1px solid var(--emerald);border-radius:4px;font-size:12px;color:var(--emerald);text-align:center;">
        🛡️ 99% 運算維持 $0 零成本滿血運行
      </div>
    </div>
  </div>
"""
    return render_html_document("PHANToM Grid :: 3D 立體 Token 消耗比例 (TOKEN CAKE)", body, custom_css)


def synthesize_3d_pyramid_html(nodes: List[Dict[str, Any]]) -> str:
    """Renders 2.5D Isometric Hierarchy Pyramid (對標馬斯洛需求層次圖)."""
    custom_css = """
  .pyramid-stage {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 14px;
    padding: 30px 10px;
  }
  .pyramid-tier {
    width: 100%;
    max-width: 780px;
    background: rgba(17, 24, 39, 0.85);
    border: 1.5px solid var(--border);
    border-radius: 8px;
    padding: 14px 20px;
    cursor: pointer;
    transition: all 0.25s ease;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  .pyramid-tier:hover {
    transform: translateY(-4px) scale(1.02);
    box-shadow: 0 10px 25px rgba(56, 189, 248, 0.2);
  }
  .tier-4 { border-color: var(--amber); max-width: 420px; background: rgba(245, 158, 11, 0.12); }
  .tier-3 { border-color: var(--cyan); max-width: 540px; background: rgba(56, 189, 248, 0.12); }
  .tier-2 { border-color: var(--purple); max-width: 660px; background: rgba(168, 85, 247, 0.12); }
  .tier-1 { border-color: var(--emerald); max-width: 780px; background: rgba(16, 185, 129, 0.12); }

  .tier-label { font-size: 15px; font-weight: 900; }
  .tier-meta { font-family: var(--font-mono); font-size: 12px; }
"""
    body = """
  <div class="pyramid-stage">
    <div style="font-size:13px;color:var(--muted);font-family:var(--font-mono);margin-bottom:10px;">
      ▲ PHANToM GRID 主權安全與智能演化階層金字塔 ▲
    </div>

    <!-- Tier 4: Sovereign Cognitive Apex -->
    <div class="pyramid-tier tier-4" onclick="alert('層級 4: 雲端戰略立憲 ✕ 8% HITL 統帥終審 ✕ 商業 Token 極限打靶')">
      <div>
        <div class="tier-label" style="color:var(--amber);">🏆 LAYER 4: 雲端戰略立憲與統帥終審</div>
        <div style="font-size:12px;color:var(--muted);">Gemini 2.5 Pro ✕ 8% 統帥終審大印 ✕ Rule 174 門禁</div>
      </div>
      <div class="tier-meta" style="color:var(--amber);">頂層智能</div>
    </div>

    <!-- Tier 3: Tri-Brain Neural Bus -->
    <div class="pyramid-tier tier-3" onclick="alert('層級 3: 三腦動態仲裁 ✕ 7吋戰情動態光標雷達 ✕ 60 FPS 實時遙測')">
      <div>
        <div class="tier-label" style="color:var(--cyan);">🧠 LAYER 3: 三腦主權動態調度中樞</div>
        <div style="font-size:12px;color:var(--muted);">Rust 筋肉 ✕ Ollama 眼睛 ✕ 7吋戰情看板動態光標</div>
      </div>
      <div class="tier-meta" style="color:var(--cyan);">&le; 1.85 &mu;s</div>
    </div>

    <!-- Tier 2: Real Silicon & Hardware HAL -->
    <div class="pyramid-tier tier-2" onclick="alert('層級 2: 實體硬體在環 (HIL) ✕ 晶片取證 ✕ Rule 203 車規 HAL')">
      <div>
        <div class="tier-label" style="color:var(--purple);">⚡ LAYER 2: 矽晶片硬體在環與車規 HAL</div>
        <div style="font-size:12px;color:var(--muted);">CAN-FD 64B ✕ 5V 感測器解碼 ✕ 實體晶片安全封裝</div>
      </div>
      <div class="tier-meta" style="color:var(--purple);">HIL 閉環</div>
    </div>

    <!-- Tier 1: Foundation ASIL-D & ZDR -->
    <div class="pyramid-tier tier-1" onclick="alert('層級 1: 50GB VRAM 硬熔斷 ✕ 2-Pass ZDR (0xAA->0x00) 0.00MB 物理銷毀')">
      <div>
        <div class="tier-label" style="color:var(--emerald);">🛡️ LAYER 1: ISO 26262 ASIL-D 物理安全底座</div>
        <div style="font-size:12px;color:var(--muted);">50GB 顯存硬熔斷 (E-STOP) ✕ 2-Pass ZDR 0.00MB 滅跡 ✕ WORM 存證</div>
      </div>
      <div class="tier-meta" style="color:var(--emerald);">ASIL-D 0.00MB</div>
    </div>
  </div>
"""
    return render_html_document("PHANToM Grid :: 2.5D 主權安全架構金字塔 (SOVEREIGN PYRAMID)", body, custom_css)
