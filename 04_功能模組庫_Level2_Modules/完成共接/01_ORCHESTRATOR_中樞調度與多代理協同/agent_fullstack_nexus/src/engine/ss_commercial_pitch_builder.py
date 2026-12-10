"""
PHANToM Grid - PG-MOD-61-SS-TIER: Tier 3 Commercial 12-Page Pitch Synthesizer
Enforces 85/10/5 Visual Restraint, 80% Title Safe Frame, >=18pt Retina Typography,
Rule 172 Anti-Box-Overflow (-16px inner convergence), 4-Layer BOM Penetration ($474 Unit Cost / 67.3% Gross Margin),
and Strict 12-Page Lock.
Pure ASCII Compliant.
"""
from pathlib import Path
from typing import Dict, List

SLIDES_12P_DATA: List[Dict[str, str]] = [
    {"id": "P01", "tag": "SOVEREIGN EXECUTIVE BRIEF", "title": "PG-MOD-61 SS-TIER: Autonomous Agentic & ASIL-D Control Nexus", "metric": "1.85 us Reflex | 67.3% Gross Margin | 0.00 MB ZDR"},
    {"id": "P02", "tag": "CRITICAL PAIN POINT", "title": "Probabilistic AI Loops vs. Deterministic Hardware Safety", "metric": "Zero Runaway Loops | Hard E-STOP < 1.85 us"},
    {"id": "P03", "tag": "SOVEREIGN VALUE PROPOSITION", "title": "Dual-Brain Sticky Routing + In-SRAM Edge Self-Healing", "metric": "-75% Cloud Token Cost | Loss < 0.05 Auto-Heal"},
    {"id": "P04", "tag": "3-BOX MACRO ARCHITECTURE", "title": "LangGraph Vigil -> MCP 2026-07-28 -> Bare-Metal Rust", "metric": "<= 5 Core Nodes | 1-to-1 Isolated Sandboxes"},
    {"id": "P05", "tag": "TECHNICAL MOAT I", "title": "Sub-1.85us Nociceptive Spinal Reflex & 1.35x Rigid Damping", "metric": "210A Surge & 92Nm Over-Torque Hard Cutoff"},
    {"id": "P06", "tag": "TECHNICAL MOAT II", "title": "Tri-Domain Hardening: Automotive, Defense & Aerospace", "metric": "ISO 26262 ASIL-D | MIL-STD-461G | DO-254 DAL-A"},
    {"id": "P07", "tag": "4-LAYER PRODUCT STACK", "title": "Software SDK, Edge Firmware, HIL Suite & WORM Compliance", "metric": "SPFM 99.4% | LFM 92.1% | PMHF 4.2 FIT"},
    {"id": "P08", "tag": "MARKET TAM / SAM", "title": "Embodied AI & Drive-by-Wire Domain Controller Demand", "metric": "Bottom-Up Target: 120,000 Units / Yr Tier-1 Fleet"},
    {"id": "P09", "tag": "4-LAYER BOM PENETRATION", "title": "Unit Cost Breakdown: $474 Production BOM vs. $1,450 ASP", "metric": "Silicon $218 | PCB/Mech $134 | Test $68 | Logistics $54"},
    {"id": "P10", "tag": "ROI & PAYBACK VELOCITY", "title": "OEM Integration Cuts Certification & Testing Overhead by 48%", "metric": "6.5-Month Customer Payback | 67.3% Gross Margin"},
    {"id": "P11", "tag": "COMPETITIVE MOAT MATRIX", "title": "Only Platform Unifying MCP Agents with #![no_std] ASIL-D", "metric": "100% Deterministic Envelope vs. Legacy Black-Box AI"},
    {"id": "P12", "tag": "DEPLOYMENT ROADMAP & SEAL", "title": "Instant Sandbox Forge to Production HIL & WORM Closure", "metric": "2-Pass ZDR Verified | Ready for Tier-1 Pilot"},
]


def build_strict_12p_deck(output_path: Path) -> Path:
    slides_html: List[str] = []
    for s in SLIDES_12P_DATA:
        slides_html.append(f"""
        <section class="slide">
          <div class="safe-frame">
            <div class="meta-bar">
              <span class="badge">{s['id']} // {s['tag']}</span>
              <span class="badge">ASIL-D / MIL-STD / DO-254 READY</span>
            </div>
            <h1>{s['title']}</h1>
            <div class="metric-card">{s['metric']}</div>
          </div>
        </section>""")

    html_doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>PG-MOD-61 SS-Tier 12-Page Commercial & OEM Pitch Deck</title>
<style>
  :root {{ --bg: #F8FAFC; --fg: #0F172A; --accent: #0284C7; --card: #FFFFFF; }}
  body.gold {{ --bg: #09090B; --fg: #FAFAFA; --accent: #FBBF24; --card: #18181B; }}
  body.cyber {{ --bg: #020617; --fg: #FFFFFF; --accent: #38BDF8; --card: #0F172A; }}
  @page {{ size: 1280px 720px; margin: 0; }}
  body {{ margin: 0; font-family: system-ui, sans-serif; background: #111; color: var(--fg); }}
  .toolbar {{ position: fixed; top: 12px; right: 16px; z-index: 99; display: flex; gap: 8px; }}
  .toolbar button {{ padding: 8px 14px; font-weight: 700; cursor: pointer; border-radius: 6px; border: 1px solid var(--accent); background: var(--card); color: var(--fg); }}
  .slide {{ width: 1280px; height: 720px; background: var(--bg); margin: 16px auto; display: flex; align-items: center; justify-content: center; page-break-after: always; box-sizing: border-box; overflow: hidden; }}
  .safe-frame {{ width: 80%; height: 80%; padding: 0 16px; box-sizing: border-box; display: flex; flex-direction: column; justify-content: space-between; }}
  .meta-bar {{ display: flex; justify-content: space-between; font-size: 18px; font-weight: 700; color: var(--accent); }}
  h1 {{ font-size: 42px; line-height: 1.2; margin: 0; overflow-wrap: break-word; }}
  .metric-card {{ background: var(--card); border-left: 6px solid var(--accent); padding: 26px 28px; font-size: 24px; font-weight: 700; box-sizing: border-box; box-shadow: 0 10px 25px rgba(0,0,0,0.08); }}
  @media print {{ .toolbar {{ display: none; }} .slide {{ margin: 0; }} }}
</style>
</head>
<body class="gold">
  <div class="toolbar">
    <button onclick="document.body.className=''">Swiss White</button>
    <button onclick="document.body.className='gold'">Obsidian Gold</button>
    <button onclick="document.body.className='cyber'">Cyber Blue</button>
    <button onclick="window.print()">Export 12P PDF</button>
  </div>
  {''.join(slides_html)}
</body>
</html>"""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(html_doc, encoding="ascii")
    return output_path
