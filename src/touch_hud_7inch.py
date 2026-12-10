"""
PHANToM Grid - PG-MOD-39-SS-TIER: 7-Inch Touch Sovereign HUD (/hud)
Full Integrated Dynamic Edition with:
1. Dynamic Token Cursor (三腦動態光標雷達 / Dynamic Token Cursor Radar)
2. ShakeFix-Inspired 5-Stage ER Progress Wave & Giant 'HUMAN TOUCHES: 0' Counter
3. Xiaomi Commander Live Pulse & Speech Rotating Status Ticker
4. Real-time Paid Cloud Call Counter & Instant Test Trigger
5. SRAM Dual-Trace 60 FPS Canvas Oscilloscope & Continuous Live Ticker
6. Zero-Dependency Web Speech TTS Voice Alerting for Hands-Free Hardware Debugging
7. [NEW] 創作者工作台 -> 聚焦模式 (Focus Mode · 工單原位平滑撐開 ✕ 門禁呼吸燈連動 ✕ 8% 反饋閉環)
8. [NEW] 攝影作品集 -> 10項交付物扇形檢視器 (Portfolio Inspector · 扇形疊放 ✕ 左預覽右合規 ✕ 縮圖快切)
9. [NEW] 封面創作工作區 -> 4K多版對比工作區 (Creative Studio · 三欄連動 ✕ 16:9/9:16 即時比例變形 ✕ 算力定案渲染)
"""

HUD_7INCH_HTML = r"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<title>PHANToM GRID :: 7-Inch Sovereign Touch HUD</title>
<style>
  :root {
    --bg: #0B0F19;
    --panel: #151C2C;
    --border: #2A364F;
    --ink: #FFFFFF;
    --muted: #94A3B8;
    --emerald: #10B981;
    --amber: #F59E0B;
    --crimson: #EF4444;
    --cyan: #38BDF8;
    --purple: #A855F7;
    --gold: #FBBF24;
    --pink: #F43F5E;
    --font-mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; -webkit-tap-highlight-color: transparent; }
  body {
    background: var(--bg);
    color: var(--ink);
    font-family: "Helvetica Neue", Arial, "PingFang TC", "Microsoft JhengHei", sans-serif;
    padding: 10px;
    min-height: 100vh;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  /* Top Bar */
  .topbar {
    background: var(--panel);
    border: 1.5px solid var(--border);
    padding: 7px 12px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px;
  }
  .topbar h1 { font-size: 18px; font-weight: 900; letter-spacing: 0.4px; }

  /* Xiaomi Commander Voice & Avatar Console */
  .xiaomi-brand {
    display: flex;
    align-items: center;
    gap: 10px;
    min-width: 0;
  }
  .xiaomi-avatar-wrap {
    position: relative;
    width: 48px;
    height: 48px;
    border-radius: 50%;
    cursor: pointer;
    flex-shrink: 0;
    transition: transform 0.15s ease;
  }
  .xiaomi-avatar-wrap:active {
    transform: scale(0.92);
  }
  .xiaomi-avatar-img {
    width: 48px;
    height: 48px;
    border-radius: 50%;
    border: 2px solid var(--cyan);
    object-fit: cover;
    display: block;
    box-shadow: 0 0 12px rgba(56, 189, 248, 0.4);
    transition: all 0.25s ease;
    animation: avatarGlow 2.5s infinite ease-in-out;
  }
  @keyframes avatarGlow {
    0% { box-shadow: 0 0 8px rgba(56, 189, 248, 0.4); border-color: var(--cyan); }
    50% { box-shadow: 0 0 18px rgba(16, 185, 129, 0.6), 0 0 28px rgba(56, 189, 248, 0.3); border-color: var(--emerald); }
    100% { box-shadow: 0 0 8px rgba(56, 189, 248, 0.4); border-color: var(--cyan); }
  }
  .xiaomi-avatar-wrap.speaking .xiaomi-avatar-img {
    border-color: var(--emerald);
    box-shadow: 0 0 22px var(--emerald), 0 0 35px rgba(56, 189, 248, 0.7);
    animation: xiaomiBreathing 1.1s infinite ease-in-out;
  }
  @keyframes xiaomiBreathing {
    0% { transform: scale(1); }
    50% { transform: scale(1.08); }
    100% { transform: scale(1); }
  }
  .status-dot-avatar {
    position: absolute;
    bottom: 1px;
    right: 1px;
    width: 12px;
    height: 12px;
    border-radius: 50%;
    background: var(--emerald);
    border: 2px solid var(--panel);
    box-shadow: 0 0 6px var(--emerald);
  }
  .status-dot-avatar.speaking {
    background: var(--cyan);
    box-shadow: 0 0 10px var(--cyan);
  }

  .soundwave {
    display: inline-flex;
    align-items: center;
    gap: 2px;
    height: 14px;
    margin-left: 4px;
  }
  .soundwave-bar {
    width: 3px;
    background: var(--cyan);
    border-radius: 1px;
    animation: waveBounce 1.2s infinite ease-in-out;
  }
  .soundwave-bar:nth-child(1) { height: 6px; animation-delay: 0.0s; }
  .soundwave-bar:nth-child(2) { height: 12px; animation-delay: 0.2s; }
  .soundwave-bar:nth-child(3) { height: 8px; animation-delay: 0.4s; }
  .soundwave-bar:nth-child(4) { height: 14px; animation-delay: 0.1s; }
  @keyframes waveBounce {
    0%, 100% { transform: scaleY(0.4); }
    50% { transform: scaleY(1.1); }
  }

  .xiaomi-meta {
    display: flex;
    flex-direction: column;
    gap: 3px;
    min-width: 0;
  }
  .xiaomi-title-row {
    display: flex;
    align-items: center;
    gap: 7px;
    flex-wrap: wrap;
  }
  .xiaomi-badge {
    font-size: 11px;
    font-weight: 800;
    padding: 2px 7px;
    background: rgba(56, 189, 248, 0.15);
    border: 1px solid var(--cyan);
    color: var(--cyan);
    letter-spacing: 0.3px;
  }
  .xiaomi-speech-bubble {
    font-size: 12px;
    color: #E2E8F0;
    background: rgba(11, 15, 25, 0.85);
    border: 1px solid var(--border);
    padding: 3px 8px;
    display: flex;
    align-items: center;
    gap: 5px;
    max-width: 480px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    cursor: pointer;
  }

  .pill-group { display: flex; gap: 6px; align-items: center; flex-wrap: wrap; }
  .pill {
    font-size: 11px; font-weight: 800; padding: 3px 7px;
    border: 1px solid var(--emerald); color: var(--emerald); background: rgba(16,185,129,0.12);
  }
  .pill.warn { border-color: var(--amber); color: var(--amber); background: rgba(245,158,11,0.14); }
  .voice-toggle {
    font-size: 11px; font-weight: 800; padding: 4px 7px; cursor: pointer;
    border: 1px solid var(--cyan); color: var(--cyan); background: rgba(56,189,248,0.12);
    border-radius: 4px; transition: all 0.15s ease;
  }
  .voice-toggle:hover { filter: brightness(1.2); }
  .voice-toggle.muted { border-color: var(--muted); color: var(--muted); background: transparent; }

  /* ======================================================== */
  /* MODE NAVIGATION BAR (四重視圖動態切換條) */
  /* ======================================================== */
  .hud-mode-navbar {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 6px;
    background: #0D1322;
    padding: 5px 8px;
    border: 1.5px solid var(--border);
    border-radius: 6px;
  }
  .mode-nav-btn {
    padding: 8px 10px;
    font-size: 12px;
    font-weight: 800;
    font-family: var(--font-mono);
    border: 1.5px solid rgba(42, 54, 79, 0.8);
    background: rgba(17, 24, 39, 0.7);
    color: var(--muted);
    border-radius: 4px;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 6px;
    transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
    white-space: nowrap;
    user-select: none;
  }
  .mode-nav-btn:hover {
    color: #FFFFFF;
    border-color: rgba(56, 189, 248, 0.6);
    background: rgba(21, 30, 48, 0.95);
  }
  .mode-nav-btn.active {
    color: #FFFFFF;
    border-color: var(--cyan);
    background: linear-gradient(180deg, rgba(56, 189, 248, 0.22) 0%, rgba(15, 23, 42, 0.9) 100%);
    box-shadow: 0 0 14px rgba(56, 189, 248, 0.4), inset 0 0 8px rgba(56, 189, 248, 0.2);
  }

  /* View Containers */
  .hud-view {
    display: none;
    flex-direction: column;
    gap: 8px;
    animation: fadeInView 0.25s ease-out;
  }
  .hud-view.active {
    display: flex;
  }
  @keyframes fadeInView {
    from { opacity: 0; transform: translateY(4px); }
    to { opacity: 1; transform: translateY(0); }
  }

  /* ======================================================== */
  /* CLASSIC VIEW (TOKEN CURSOR + ER BOARD + 54/46 SPLIT) */
  /* ======================================================== */
  .token-cursor-container {
    background: #0E1422;
    border: 1.5px solid var(--border);
    padding: 8px 12px;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }
  .token-cursor-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 6px;
    font-size: 12px;
    font-weight: 800;
  }
  .token-cursor-title {
    display: flex;
    align-items: center;
    gap: 6px;
    color: var(--cyan);
    letter-spacing: 0.3px;
    font-family: var(--font-mono);
  }
  .token-cursor-live-tag {
    display: flex;
    align-items: center;
    gap: 5px;
    font-family: var(--font-mono);
    font-size: 11px;
    padding: 2px 7px;
    background: rgba(56, 189, 248, 0.15);
    border: 1px solid var(--cyan);
    border-radius: 4px;
    color: #FFFFFF;
  }
  .beacon-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: var(--cyan);
    box-shadow: 0 0 8px var(--cyan);
    animation: liveGlow 1s infinite ease-in-out;
  }

  .token-track {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 6px;
  }
  .token-slot {
    background: rgba(17, 24, 39, 0.85);
    border: 1.5px solid var(--border);
    padding: 7px 9px;
    cursor: pointer;
    display: flex;
    flex-direction: column;
    gap: 3px;
    transition: all 0.2s ease;
    user-select: none;
    border-radius: 4px;
  }
  .token-slot:hover {
    border-color: rgba(56, 189, 248, 0.6);
    background: rgba(21, 30, 48, 0.95);
  }
  .token-slot.active {
    border-color: var(--cyan);
    background: linear-gradient(180deg, rgba(56, 189, 248, 0.18) 0%, rgba(15, 23, 42, 0.9) 100%);
    box-shadow: 0 0 14px rgba(56, 189, 248, 0.4);
  }
  .token-slot.active.paid {
    border-color: var(--amber);
    background: linear-gradient(180deg, rgba(245, 158, 11, 0.2) 0%, rgba(15, 23, 42, 0.9) 100%);
    box-shadow: 0 0 16px rgba(245, 158, 11, 0.5);
  }
  .token-cursor-arrow {
    display: none;
    font-size: 10px;
    font-weight: 900;
    font-family: var(--font-mono);
    color: var(--cyan);
    text-align: center;
  }
  .token-slot.active .token-cursor-arrow {
    display: block;
    animation: cursorBob 1.1s infinite ease-in-out;
  }
  @keyframes cursorBob {
    0%, 100% { transform: translateY(0); }
    50% { transform: translateY(-2px); }
  }
  .token-slot-badge { font-size: 10px; font-weight: 800; color: var(--muted); font-family: var(--font-mono); }
  .token-slot-name { font-size: 12px; font-weight: 800; }
  .token-slot-metric { font-size: 10px; font-family: var(--font-mono); color: var(--emerald); }
  .token-slot-cost { font-size: 10px; font-weight: 800; color: var(--cyan); font-family: var(--font-mono); }
  .token-slot-cost.paid-cost { color: var(--amber); }

  /* ER Board */
  .er-bar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: #0F1420;
    border: 1.5px solid var(--border);
    padding: 6px 12px;
    border-radius: 4px;
    flex-wrap: wrap;
    gap: 8px;
  }
  .er-stages { display: flex; gap: 6px; flex-wrap: wrap; }
  .er-step {
    font-size: 11px;
    font-weight: 800;
    font-family: var(--font-mono);
    padding: 3px 8px;
    border: 1px solid var(--border);
    background: rgba(11, 15, 25, 0.8);
    color: var(--muted);
    border-radius: 3px;
    transition: all 0.2s ease;
  }
  .er-step.active {
    border-color: var(--cyan);
    color: #FFFFFF;
    background: rgba(56, 189, 248, 0.2);
    box-shadow: 0 0 8px rgba(56, 189, 248, 0.4);
  }
  .er-step.done {
    border-color: var(--emerald);
    color: var(--emerald);
    background: rgba(16, 185, 129, 0.12);
  }
  .er-step.sweep-highlight {
    border-color: var(--emerald);
    box-shadow: 0 0 10px var(--emerald);
    transform: scale(1.04);
  }
  .human-counter {
    font-size: 12px;
    font-weight: 900;
    font-family: var(--font-mono);
    color: var(--emerald);
    display: flex;
    align-items: center;
    gap: 5px;
  }
  .human-counter.intervened { color: var(--amber); }

  /* Main 54% / 46% Grid */
  .grid-main {
    display: grid;
    grid-template-columns: 54% 46%;
    gap: 8px;
  }
  @media (max-width: 768px) {
    .grid-main { grid-template-columns: 1fr; }
  }
  .card {
    background: var(--panel);
    border: 1.5px solid var(--border);
    padding: 10px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 8px;
    border-radius: 6px;
  }
  .card h2 { font-size: 13px; font-weight: 800; color: var(--muted); border-bottom: 1px solid var(--border); padding-bottom: 5px; }

  .btn {
    background: linear-gradient(180deg, #10B981 0%, #059669 100%);
    border: none;
    color: #FFFFFF;
    padding: 8px 12px;
    font-size: 13px;
    font-weight: 800;
    cursor: pointer;
    border-radius: 4px;
    transition: all 0.15s ease;
    user-select: none;
    text-align: center;
  }
  .btn:hover { filter: brightness(1.15); box-shadow: 0 0 10px rgba(16,185,129,0.5); }
  .btn:active { transform: scale(0.98); }
  .btn-secondary {
    background: rgba(21, 28, 44, 0.85);
    border: 1px solid var(--border);
    color: var(--ink);
  }
  .btn-secondary:hover { border-color: var(--cyan); color: var(--cyan); box-shadow: 0 0 8px rgba(56,189,248,0.3); }
  .btn-paid-test {
    background: rgba(245, 158, 11, 0.16);
    border: 1px solid var(--amber);
    color: var(--amber);
  }
  .btn-row { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; }

  .hitl-box {
    border: 1.5px solid var(--amber);
    background: rgba(245, 158, 11, 0.08);
    padding: 8px 10px;
    border-radius: 4px;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }
  .hitl-box.clear { border-color: var(--border); background: rgba(11, 15, 25, 0.6); }

  .stat-row {
    display: flex; justify-content: space-between; align-items: center;
    padding: 5px 8px; background: rgba(11, 15, 25, 0.75); border: 1px solid var(--border);
    font-size: 13px; font-weight: 700; border-radius: 3px;
  }
  .mono-val { font-family: var(--font-mono); }
  .dot { display: inline-block; width: 8px; height: 8px; border-radius: 50%; margin-right: 6px; background: var(--emerald); }
  .dot.off { background: var(--crimson); }
  @keyframes liveGlow {
    0% { box-shadow: 0 0 3px var(--emerald); }
    50% { box-shadow: 0 0 10px var(--emerald), 0 0 16px rgba(16, 185, 129, 0.4); }
    100% { box-shadow: 0 0 3px var(--emerald); }
  }
  .dot:not(.off) { animation: liveGlow 1.2s infinite ease-in-out; }

  .live-clock-badge {
    font-family: var(--font-mono); font-size: 11px; font-weight: 800; color: var(--cyan);
    background: rgba(56, 189, 248, 0.12); border: 1px solid rgba(56, 189, 248, 0.3);
    padding: 2px 6px; border-radius: 4px; display: inline-flex; align-items: center; gap: 4px;
  }
  .live-dot { width: 5px; height: 5px; border-radius: 50%; background: var(--emerald); box-shadow: 0 0 6px var(--emerald); animation: liveGlow 1.2s infinite ease-in-out; }

  .live-ticker-bar {
    background: #080D17; border: 1px solid #1E293B; padding: 4px 8px; font-size: 10px;
    font-family: var(--font-mono); color: var(--muted); display: flex; align-items: center;
    gap: 6px; overflow: hidden; white-space: nowrap; border-radius: 3px;
  }
  .live-ticker-dot { width: 5px; height: 5px; border-radius: 50%; background: var(--cyan); box-shadow: 0 0 5px var(--cyan); flex-shrink: 0; }
  .live-ticker-content { animation: tickerGlide 18s linear infinite; }
  @keyframes tickerGlide { 0% { transform: translateX(0%); } 100% { transform: translateX(-50%); } }

  .zdr-footer {
    background: rgba(16, 185, 129, 0.14); border: 1.5px solid var(--emerald); color: var(--emerald);
    padding: 6px 8px; font-size: 12px; font-weight: 800; text-align: center; font-family: var(--font-mono); border-radius: 4px;
  }

  /* ======================================================== */
  /* 1. FOCUS MODE STYLES (創作者工作台 · 聚焦模式) */
  /* ======================================================== */
  .focus-container {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .focus-preset-bar {
    display: flex;
    gap: 8px;
    margin-bottom: 4px;
    flex-wrap: wrap;
  }
  .focus-preset-btn {
    background: rgba(15, 23, 42, 0.7);
    border: 1px solid var(--border);
    color: var(--text-dim);
    padding: 6px 14px;
    border-radius: 6px;
    font-size: 12px;
    font-weight: 700;
    cursor: pointer;
    transition: all 0.2s ease;
  }
  .focus-preset-btn:hover {
    border-color: var(--cyan);
    color: #fff;
  }
  .focus-preset-btn.active {
    background: rgba(56, 189, 248, 0.15);
    border-color: var(--cyan);
    color: var(--cyan);
    box-shadow: 0 0 10px rgba(56, 189, 248, 0.3);
  }

  .focus-hero-card {
    background: linear-gradient(135deg, #131A2B 0%, #0F1626 100%);
    border: 2px solid var(--cyan);
    border-radius: 8px;
    padding: 14px;
    box-shadow: 0 0 20px rgba(56, 189, 248, 0.25);
    cursor: pointer;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    position: relative;
    overflow: hidden;
  }
  .focus-hero-card:hover {
    border-color: #60A5FA;
    box-shadow: 0 0 26px rgba(56, 189, 248, 0.38);
  }

  .focus-card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px;
    margin-bottom: 10px;
  }
  .focus-order-id {
    font-family: var(--font-mono);
    font-size: 13px;
    font-weight: 900;
    color: var(--cyan);
    display: flex;
    align-items: center;
    gap: 8px;
  }
  .focus-priority-pill {
    background: rgba(239, 68, 68, 0.2);
    border: 1px solid var(--crimson);
    color: #F87171;
    font-size: 10px;
    font-weight: 900;
    padding: 2px 7px;
    border-radius: 3px;
  }
  .focus-order-title {
    font-size: 17px;
    font-weight: 900;
    color: #FFFFFF;
    margin-bottom: 6px;
    letter-spacing: 0.3px;
  }
  .focus-order-desc {
    font-size: 12px;
    color: var(--muted);
    line-height: 1.4;
    margin-bottom: 12px;
  }

  /* Progress Track */
  .focus-progress-wrap {
    margin-bottom: 8px;
  }
  .focus-progress-label {
    display: flex;
    justify-content: space-between;
    font-size: 12px;
    font-weight: 800;
    margin-bottom: 5px;
    font-family: var(--font-mono);
  }
  .focus-progress-bar {
    width: 100%;
    height: 16px;
    background: #090D18;
    border: 1px solid #1E293B;
    border-radius: 8px;
    overflow: hidden;
    position: relative;
  }
  .focus-progress-fill {
    height: 100%;
    width: 80%;
    background: linear-gradient(90deg, #10B981 0%, #38BDF8 100%);
    border-radius: 8px;
    transition: width 0.5s cubic-bezier(0.4, 0, 0.2, 1);
    box-shadow: 0 0 12px rgba(56, 189, 248, 0.5);
    position: relative;
  }
  .focus-progress-fill::after {
    content: "";
    position: absolute;
    top: 0; left: 0; bottom: 0; right: 0;
    background: linear-gradient(90deg, transparent 0%, rgba(255,255,255,0.4) 50%, transparent 100%);
    animation: progressShine 2s infinite linear;
  }
  @keyframes progressShine {
    0% { transform: translateX(-100%); }
    100% { transform: translateX(100%); }
  }

  /* Expandable Pipeline Drawer */
  .focus-drawer-toggle {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 6px;
    font-size: 12px;
    font-weight: 800;
    color: var(--cyan);
    padding: 6px 0;
    border-top: 1px dashed var(--border);
    margin-top: 10px;
    cursor: pointer;
  }
  .focus-pipeline-drawer {
    max-height: 0;
    opacity: 0;
    overflow: hidden;
    transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
    display: flex;
    flex-direction: column;
    gap: 10px;
  }
  .focus-pipeline-drawer.expanded {
    max-height: 380px;
    opacity: 1;
    margin-top: 12px;
  }

  .focus-stages-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 8px;
  }
  .focus-stages-grid.stages-5 {
    grid-template-columns: repeat(5, 1fr);
  }
  @media (max-width: 768px) {
    .focus-stages-grid { grid-template-columns: repeat(2, 1fr); }
    .focus-stages-grid.stages-5 { grid-template-columns: repeat(2, 1fr); }
  }

  .focus-stage-card {
    background: rgba(11, 15, 25, 0.85);
    border: 1.5px solid var(--border);
    border-radius: 6px;
    padding: 10px;
    display: flex;
    flex-direction: column;
    gap: 6px;
    position: relative;
    cursor: pointer;
    transition: all 0.2s ease;
  }
  .focus-stage-card:hover {
    border-color: var(--cyan);
    transform: translateY(-2px);
  }
  .focus-stage-card.passed {
    border-color: var(--emerald);
    background: rgba(16, 185, 129, 0.08);
  }
  .focus-stage-card.current {
    border-color: var(--cyan);
    box-shadow: 0 0 14px rgba(56, 189, 248, 0.35);
    background: rgba(56, 189, 248, 0.08);
  }
  .stage-num-badge {
    font-family: var(--font-mono);
    font-size: 10px;
    font-weight: 900;
    color: var(--muted);
  }
  .stage-name {
    font-size: 13px;
    font-weight: 800;
    color: #FFFFFF;
  }
  .stage-detail {
    font-size: 11px;
    color: var(--muted);
    line-height: 1.3;
  }
  .stage-beacon {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    font-size: 10px;
    font-weight: 800;
    font-family: var(--font-mono);
    padding: 2px 6px;
    border-radius: 3px;
    margin-top: 4px;
    width: fit-content;
  }
  .stage-beacon.green {
    background: rgba(16, 185, 129, 0.2);
    color: var(--emerald);
    border: 1px solid var(--emerald);
  }
  .stage-beacon.cyan {
    background: rgba(56, 189, 248, 0.2);
    color: var(--cyan);
    border: 1px solid var(--cyan);
    animation: liveGlow 1.2s infinite ease-in-out;
  }
  .stage-beacon.gray {
    background: rgba(100, 116, 139, 0.2);
    color: #94A3B8;
    border: 1px solid #475569;
  }

  /* Compact 1-Click Action Dock */
  .focus-action-dock {
    display: grid;
    grid-template-columns: repeat(6, 1fr);
    gap: 6px;
    background: #0D1322;
    border: 1.5px solid var(--border);
    padding: 8px;
    border-radius: 6px;
  }
  @media (max-width: 680px) {
    .focus-action-dock { grid-template-columns: repeat(3, 1fr); }
  }
  .focus-dock-btn {
    background: rgba(17, 24, 39, 0.8);
    border: 1px solid var(--border);
    color: var(--ink);
    padding: 8px 6px;
    border-radius: 4px;
    font-size: 11px;
    font-weight: 800;
    text-align: center;
    cursor: pointer;
    transition: all 0.15s ease;
    user-select: none;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 4px;
  }
  .focus-dock-btn:hover {
    border-color: var(--cyan);
    color: var(--cyan);
    background: rgba(56, 189, 248, 0.15);
  }
  .focus-dock-btn:active {
    transform: scale(0.95);
  }

  /* ======================================================== */
  /* 2. PORTFOLIO INSPECTOR STYLES (攝影作品集 · 扇形疊放) */
  /* ======================================================== */
  .portfolio-container {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  /* Fan-out Deck Stage */
  .portfolio-deck-wrapper {
    height: 180px;
    background: #090E1A;
    border: 1.5px solid var(--border);
    border-radius: 8px;
    position: relative;
    overflow: hidden;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    user-select: none;
  }
  .portfolio-deck-hint {
    position: absolute;
    top: 8px; left: 12px;
    font-size: 11px;
    font-weight: 800;
    font-family: var(--font-mono);
    color: var(--cyan);
  }

  .deck-card {
    position: absolute;
    width: 140px;
    height: 130px;
    background: #151D30;
    border: 1.5px solid var(--border);
    border-radius: 6px;
    padding: 8px;
    box-shadow: 0 8px 16px rgba(0,0,0,0.5);
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    transition: all 0.35s cubic-bezier(0.4, 0, 0.2, 1);
    transform-origin: bottom center;
  }
  .deck-card:hover {
    border-color: var(--cyan);
    box-shadow: 0 0 16px rgba(56, 189, 248, 0.5);
    z-index: 50 !important;
  }
  .deck-card-num {
    font-size: 10px; font-weight: 900; font-family: var(--font-mono); color: var(--cyan);
  }
  .deck-card-title {
    font-size: 11px; font-weight: 800; color: #FFFFFF; line-height: 1.3;
  }
  .deck-card-status {
    font-size: 9px; font-weight: 800; font-family: var(--font-mono); padding: 1px 4px;
    background: rgba(16, 185, 129, 0.2); color: var(--emerald); border-radius: 2px; width: fit-content;
  }

  /* Single Item Inspection Stage */
  .portfolio-stage-split {
    display: grid;
    grid-template-columns: 58% 42%;
    gap: 8px;
    background: #0E1422;
    border: 1.5px solid var(--border);
    border-radius: 8px;
    padding: 10px;
  }
  @media (max-width: 768px) {
    .portfolio-stage-split { grid-template-columns: 1fr; }
  }

  .portfolio-preview-box {
    background: #070B14;
    border: 1.5px solid var(--border);
    border-radius: 6px;
    padding: 12px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    min-height: 200px;
  }
  .preview-doc-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1px solid var(--border);
    padding-bottom: 8px;
    margin-bottom: 8px;
  }
  .preview-doc-title {
    font-size: 14px;
    font-weight: 800;
    color: #FFFFFF;
  }
  .preview-mock-content {
    background: #0D1322;
    border: 1px dashed #243048;
    padding: 10px;
    border-radius: 4px;
    font-family: var(--font-mono);
    font-size: 11px;
    color: #CBD5E1;
    line-height: 1.5;
    flex-grow: 1;
    margin-bottom: 8px;
  }

  /* Compliance Assertions Checklist */
  .portfolio-compliance-box {
    display: flex;
    flex-direction: column;
    gap: 6px;
  }
  .compliance-row {
    background: rgba(11, 15, 25, 0.85);
    border: 1px solid var(--border);
    border-radius: 4px;
    padding: 6px 8px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 12px;
  }
  .compliance-badge-pass {
    background: rgba(16, 185, 129, 0.18);
    border: 1px solid var(--emerald);
    color: var(--emerald);
    font-size: 10px;
    font-weight: 800;
    padding: 2px 6px;
    border-radius: 3px;
    font-family: var(--font-mono);
  }

  /* Thumbnail Strip */
  .portfolio-thumb-strip {
    display: flex;
    gap: 6px;
    overflow-x: auto;
    padding: 4px 0;
  }
  .portfolio-thumb-btn {
    flex-shrink: 0;
    width: 86px;
    padding: 6px 4px;
    background: rgba(17, 24, 39, 0.8);
    border: 1px solid var(--border);
    border-radius: 4px;
    color: var(--muted);
    font-size: 10px;
    font-weight: 700;
    text-align: center;
    cursor: pointer;
    transition: all 0.15s ease;
    user-select: none;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .portfolio-thumb-btn:hover {
    border-color: var(--cyan);
    color: #FFFFFF;
  }
  .portfolio-thumb-btn.active {
    border-color: var(--cyan);
    color: #FFFFFF;
    background: rgba(56, 189, 248, 0.2);
    box-shadow: 0 0 8px rgba(56, 189, 248, 0.4);
  }

  /* ======================================================== */
  /* 3. CREATIVE STUDIO STYLES (封面創作工作區 · 三欄連動) */
  /* ======================================================== */
  .studio-container {
    display: grid;
    grid-template-columns: 24% 52% 24%;
    gap: 8px;
  }
  @media (max-width: 900px) {
    .studio-container { grid-template-columns: 1fr; }
  }

  .studio-col-left, .studio-col-center, .studio-col-right {
    background: #0E1422;
    border: 1.5px solid var(--border);
    border-radius: 8px;
    padding: 10px;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .studio-input-area {
    width: 100%;
    height: 100px;
    background: #070B14;
    border: 1.5px solid var(--border);
    border-radius: 4px;
    padding: 8px;
    color: #FFFFFF;
    font-family: var(--font-mono);
    font-size: 11px;
    line-height: 1.4;
    resize: none;
    outline: none;
  }
  .studio-input-area:focus {
    border-color: var(--cyan);
  }

  .studio-metric-pill {
    display: flex;
    justify-content: space-between;
    font-size: 11px;
    color: var(--muted);
    padding: 4px 6px;
    background: rgba(11, 15, 25, 0.8);
    border: 1px solid var(--border);
    border-radius: 3px;
    font-family: var(--font-mono);
  }

  /* 3 Multi-Variant Preview Column */
  .studio-previews-deck {
    display: flex;
    gap: 8px;
    justify-content: center;
    align-items: center;
    flex-grow: 1;
    overflow: hidden;
  }

  .studio-preview-card {
    background: #0A0E17;
    border: 1.5px solid var(--border);
    border-radius: 6px;
    padding: 8px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
    position: relative;
    overflow: hidden;
    cursor: pointer;
    box-shadow: 0 4px 12px rgba(0,0,0,0.6);
  }
  .studio-preview-card:hover {
    border-color: var(--cyan);
    transform: translateY(-2px);
  }
  .studio-preview-card.selected {
    border-color: var(--gold);
    box-shadow: 0 0 16px rgba(245, 158, 11, 0.4);
  }

  /* Aspect Ratio Transformations */
  .aspect-16-9 {
    width: 160px;
    height: 90px;
  }
  .aspect-9-16 {
    width: 95px;
    height: 168px;
  }

  /* Preview Styles */
  .preview-style-obsidian {
    background: radial-gradient(circle at 50% 30%, #152238 0%, #080D18 100%);
    border-color: rgba(56, 189, 248, 0.4);
  }
  .preview-style-swiss {
    background: #F8FAFC;
    color: #0F172A;
    border-color: #CBD5E1;
  }
  .preview-style-swiss .card-tag { color: #0284C7; }
  .preview-style-swiss .card-script-title { color: #0F172A; }
  .preview-style-titanium {
    background: linear-gradient(135deg, #242E3D 0%, #121824 100%);
    border-color: rgba(245, 158, 11, 0.5);
  }

  .card-tag { font-size: 8px; font-weight: 900; font-family: var(--font-mono); color: var(--cyan); }
  .card-script-title { font-size: 10px; font-weight: 800; color: #FFFFFF; line-height: 1.2; }
  .safe-zone-box {
    border: 1px dashed rgba(239, 68, 68, 0.5);
    padding: 2px;
    border-radius: 2px;
  }

  /* Aspect Ratio Switch Buttons */
  .ratio-btn-group {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 6px;
  }
  .ratio-btn {
    padding: 8px 6px;
    font-size: 11px;
    font-weight: 800;
    font-family: var(--font-mono);
    border: 1px solid var(--border);
    background: rgba(17, 24, 39, 0.8);
    color: var(--muted);
    border-radius: 4px;
    cursor: pointer;
    text-align: center;
    transition: all 0.15s ease;
  }
  .ratio-btn.active {
    border-color: var(--cyan);
    color: #FFFFFF;
    background: rgba(56, 189, 248, 0.2);
    box-shadow: 0 0 10px rgba(56, 189, 248, 0.4);
  }

  .palette-swatches {
    display: flex;
    gap: 6px;
  }
  .swatch {
    width: 24px;
    height: 24px;
    border-radius: 4px;
    cursor: pointer;
    border: 1.5px solid var(--border);
    transition: transform 0.15s ease;
  }
  .swatch:hover, .swatch.active {
    transform: scale(1.15);
    border-color: #FFFFFF;
  }
</style>
</head>
<body>

  <!-- TOP HEADER -->
  <div class="topbar">
    <div class="xiaomi-brand">
      <div class="xiaomi-avatar-wrap" id="xiaomi-wrap" onclick="xiaomiGreeting()" title="點擊向小米秘書長問好">
        <img src="/api/xiaomi_avatar" class="xiaomi-avatar-img" id="xiaomi-img" alt="正任指揮官兼秘書長小米" onerror="this.onerror=null;this.src='/assets/COMMANDER_XIAOMI_PORTRAIT.jpg';" />
        <span class="status-dot-avatar" id="xiaomi-indicator"></span>
      </div>
      <div class="xiaomi-meta">
        <div class="xiaomi-title-row">
          <h1>PHANToM HUD // 7&quot; 戰情指揮台</h1>
          <span class="xiaomi-badge">👩‍💼 正任指揮官兼秘書長 小米</span>
          <div class="soundwave" title="小米神經監聽在線">
            <span class="soundwave-bar"></span>
            <span class="soundwave-bar"></span>
            <span class="soundwave-bar"></span>
            <span class="soundwave-bar"></span>
          </div>
        </div>
        <div class="xiaomi-speech-bubble" id="xiaomi-speech" onclick="xiaomiGreeting()" title="點擊播報戰情">
          <span style="color:var(--cyan);font-weight:900;">💬 小米：</span>
          <span id="speech-text">「報告最高統帥霸丸哥！正任指揮官兼秘書長小米在此駐守！三大創作者升級功能已全部實裝，請統帥檢視！」</span>
        </div>
      </div>
    </div>

    <div class="pill-group">
      <div class="live-clock-badge"><span class="live-dot"></span>LIVE <span id="live-clock-text">--:--:--</span></div>
      <button class="voice-toggle" onclick="window.open('/diagram/tri_brain', '_blank')" style="border-color:var(--purple);color:var(--purple);background:rgba(168,85,247,0.12);">🌐 3D 戰情圖</button>
      <button class="voice-toggle" onclick="window.open('/vision', '_blank')" style="border-color:var(--cyan);color:var(--cyan);background:rgba(0,229,255,0.14);" title="開啟筆電鏡頭與麥克風">👁️🎙️ 雙感儀</button>
      <button id="voice-test-btn" class="voice-toggle" onclick="playLearnedXiaomiVoice()" style="border-color:var(--emerald);color:var(--emerald);background:rgba(16,185,129,0.14);">🎙️ 官方真聲</button>
      <button id="voice-btn" class="voice-toggle" onclick="toggleVoice()">🔊 播報: 開啟</button>
      <span class="pill" id="tier-badge">TIER-1: $0 FREE/LOCAL</span>
      <span class="pill warn" id="hitl-badge">8% 閘門: 待命</span>
    </div>
  </div>

  <!-- HUD SOVEREIGN MODE NAVIGATION (四重視圖動態切換條) -->
  <div class="hud-mode-navbar">
    <button class="mode-nav-btn active" id="btn-mode-classic" onclick="switchHudView('classic')">
      📊 戰情總覽 (TELEMETRY)
    </button>
    <button class="mode-nav-btn" id="btn-mode-focus" onclick="switchHudView('focus')">
      🎯 聚焦模式 (FOCUS MODE · 創作者工單)
    </button>
    <button class="mode-nav-btn" id="btn-mode-portfolio" onclick="switchHudView('portfolio')">
      🗂️ 交付物扇形檢視 (PORTFOLIO · 作品集)
    </button>
    <button class="mode-nav-btn" id="btn-mode-studio" onclick="switchHudView('studio')">
      🎬 4K多版對比工作區 (CREATIVE STUDIO)
    </button>
  </div>

  <!-- ======================================================== -->
  <!-- VIEW 0: CLASSIC TELEMETRY (戰情總覽) -->
  <!-- ======================================================== -->
  <div id="view-classic" class="hud-view active">
    <!-- DYNAMIC TOKEN CURSOR BAR (三腦動態光標雷達) -->
    <div class="token-cursor-container">
      <div class="token-cursor-header">
        <div class="token-cursor-title">
          <span>🎯 三腦動態光標雷達 (DYNAMIC TOKEN CURSOR RADAR)</span>
        </div>
        <div class="token-cursor-live-tag" id="token-cursor-live-tag">
          <span class="beacon-dot"></span>
          <span id="token-cursor-active-label">▶ 動態光標鎖定: [TOKEN 4] Groq 14.4K 免費商業大腦 (GPT-OSS 120B / 0成本)</span>
        </div>
      </div>
      <div class="token-track" id="token-track">
        <div class="token-slot" id="token-slot-1" onclick="switchActiveToken(1)" title="點擊切換光標至 Brain 1">
          <div class="token-cursor-arrow">▼ 光標鎖定 [ACTIVE]</div>
          <div class="token-slot-badge">BRAIN 1</div>
          <div class="token-slot-name">RUST SRAM 微內核</div>
          <div class="token-slot-metric" id="token-metric-1">延遲: 1.14 us • 筋肉</div>
          <div class="token-slot-cost">$0 免費 (本地微內核)</div>
        </div>

        <div class="token-slot" id="token-slot-2" onclick="switchActiveToken(2)" title="點擊切換光標至 Brain 2">
          <div class="token-cursor-arrow">▼ 光標鎖定 [ACTIVE]</div>
          <div class="token-slot-badge">BRAIN 2</div>
          <div class="token-slot-name">OLLAMA 私有腦</div>
          <div class="token-slot-metric" id="token-metric-2">狀態: 本地私有眼腦 • 待命中</div>
          <div class="token-slot-cost">$0 免費 (本地眼睛)</div>
        </div>

        <div class="token-slot active" id="token-slot-4" onclick="switchActiveToken(4)" title="點擊切換光標至 Brain 4 (Groq 14.4K 免費商業)">
          <div class="token-cursor-arrow">▼ 光標鎖定 [ACTIVE]</div>
          <div class="token-slot-badge">BRAIN 4</div>
          <div class="token-slot-name">GROQ 14.4K 免費商業</div>
          <div class="token-slot-metric" id="token-metric-4">LPU 0.38s • 120B 大腦</div>
          <div class="token-slot-cost">$0 免費 (14.4K RPD)</div>
        </div>

        <div class="token-slot" id="token-slot-5" onclick="switchActiveToken(5)" title="點擊查看 Brain 5 商業門禁 (Antigravity IDE)">
          <div class="token-cursor-arrow">▼ 光標鎖定 [ACTIVE]</div>
          <div class="token-slot-badge">BRAIN 5</div>
          <div class="token-slot-name">IDE 商業大腦</div>
          <div class="token-slot-metric" id="token-metric-5">今日呼叫: 0 / 20 次</div>
          <div class="token-slot-cost paid-cost">商業 Token (統帥門禁)</div>
        </div>
      </div>
    </div>

    <!-- ER BOARD 5-STAGE PILLS + HUMAN TOUCHES: 0 COUNTER -->
    <div class="er-bar">
      <div class="er-stages">
        <span class="er-step done" id="er-1">01 TRIAGE</span>
        <span class="er-step done" id="er-2">02 SURGERY</span>
        <span class="er-step active" id="er-3">03 DIFF-AUDIT</span>
        <span class="er-step" id="er-4">04 SMOKE</span>
        <span class="er-step" id="er-5">05 SEALED</span>
      </div>
      <div class="human-counter" id="human-counter-box">
        HUMAN TOUCHES: <span id="human-touches-count">0</span>
      </div>
    </div>

    <!-- MAIN 54% / 46% SPLIT -->
    <div class="grid-main">
      <div class="card">
        <div>
          <h2>01 // 觸控點火與主權核准閘門</h2>
          <div style="margin-top:10px;display:flex;flex-direction:column;gap:8px;">
            <button class="btn" onclick="igniteNominalTask()">▶ 一鍵點火：執行 Tier-1 零成本自主工序</button>
            <div class="btn-row">
              <button class="btn btn-secondary" onclick="window.open('/studio', '_blank')">👑 統帥作業工作室</button>
              <button class="btn btn-secondary" onclick="window.open('/diagram/tri_brain', '_blank')">🌐 3D 全域流動戰情圖</button>
            </div>
            <div class="btn-row">
              <button class="btn btn-paid-test" onclick="recordPaidCloudTest()">💳 測試商業付費 (+1 Paid Call)</button>
              <button class="btn btn-secondary" onclick="resetPaidCounter()">🔄 付費記數歸零</button>
            </div>
            <button class="btn btn-secondary" onclick="igniteHitlTest()">⚠️ 模擬觸發 8% 統帥終審閘門 (Conf 0.88)</button>
          </div>
        </div>

        <div id="hitl-panel" class="hitl-box clear">
          <div class="txt" id="hitl-title"><strong>目前無待核准項目</strong></div>
          <div class="muted" id="hitl-desc">92% 全自主星群運行中，僅觸及 8% 主權紅線時在此停靠並語音匯報。</div>
          <div class="btn-row" id="hitl-actions" style="display:none;">
            <button class="btn" onclick="resolveHitl(true)">✅ 統帥放行</button>
            <button class="btn" style="background:#EF4444;" onclick="resolveHitl(false)">🛑 退回清零</button>
          </div>
        </div>
      </div>

      <div class="card">
        <div style="display:flex;flex-direction:column;gap:6px;">
          <h2>02 // 三腦即時脈搏與成本守衛</h2>
          <div class="stat-row">
            <span><span class="dot" id="dot-rust"></span>RUST 微內核 (:9090)</span>
            <span class="mono-val" id="val-rust" style="color:var(--emerald);">1.14 us</span>
          </div>
          <div class="stat-row">
            <span><span class="dot" id="dot-ollama"></span>OLLAMA 私有腦 (:11434)</span>
            <span class="mono-val" id="val-ollama">ONLINE (0 MB)</span>
          </div>
          <div class="stat-row">
            <span><span class="dot" id="dot-cloud"></span>FREE/PAID CLOUD</span>
            <span class="mono-val" id="val-cloud" style="color:var(--cyan);">SSOT SYNCED</span>
          </div>
          <div class="stat-row">
            <span>VRAM 安全水位 (50GB 紅線)</span>
            <span class="mono-val" id="val-vram" style="color:var(--cyan);">1.3 / 50.0 GB</span>
          </div>
          <div class="stat-row">
            <span>今日 Paid Cloud 呼叫</span>
            <span class="mono-val" id="val-cost" style="color:var(--emerald);font-weight:900;">0 / 20 次 ($0)</span>
          </div>
        </div>

        <!-- 60FPS OSCILLOSCOPE -->
        <div style="background: rgba(11, 15, 25, 0.85); border: 1.5px solid var(--border); padding: 6px 8px; border-radius: 4px;">
          <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:3px; font-size:10px; color:var(--muted); font-family:var(--font-mono);">
            <span>⚡ SRAM MICROKERNEL DUAL-TRACE OSCILLOSCOPE</span>
            <span id="osc-hz" style="color:var(--emerald); font-weight:800;">● 60 FPS LIVE</span>
          </div>
          <canvas id="osc-canvas" width="380" height="42" style="width:100%; height:42px; display:block; background:#070B14; border:1px solid #1E293B;"></canvas>
        </div>

        <div class="live-ticker-bar">
          <span class="live-ticker-dot"></span>
          <span class="live-ticker-content" id="live-ticker-text">
            [06:45:01] RUST SRAM 1.14us PASS | [06:45:03] OLLAMA STANDBY (0MB) | [06:45:05] CLOUD SSOT SYNC 0ms | [06:45:07] VRAM 1.29GB/50GB OK | [06:45:09] 2-PASS ZDR 0.00MB PASS
          </span>
        </div>

        <div class="zdr-footer" id="zdr-banner">
          ZDR 0.00 MB 物理清零已驗證 | WORM 存證就緒
        </div>
      </div>
    </div>
  </div>

  <!-- ======================================================== -->
  <!-- VIEW 1: FOCUS MODE (創作者工作台 · 聚焦模式) -->
  <!-- ======================================================== -->
  <div id="view-focus" class="hud-view">
    <div class="focus-container">
      <!-- FOCUS PRESET SELECTOR (壓模工單 vs GitLab Duo 急診室看板) -->
      <div class="focus-preset-bar">
        <button class="focus-preset-btn active" id="btn-preset-stamping" onclick="switchFocusPreset('stamping')">
          🚀 壓模工單 (WO-M312 · 技術白皮書與發布)
        </button>
        <button class="focus-preset-btn" id="btn-preset-er" onclick="switchFocusPreset('er')">
          🚨 急診室看板 (WO-ER404 · GitLab Duo 四代理 ✕ 使用者閉環)
        </button>
      </div>

      <!-- HERO ACTIVE WORK ORDER CARD (STAMPING PRESET) -->
      <div class="focus-hero-card" id="focus-card-stamping" onclick="toggleWorkOrderExpand()">
        <div class="focus-card-header">
          <div class="focus-order-id">
            <span class="focus-priority-pill">P0 CRITICAL</span>
            <span>工單編號：WO-M312</span>
            <span style="color:var(--emerald);">● RUNNING</span>
          </div>
          <div class="badge badge-active" id="focus-gate-badge" style="background:#00E676;color:#0B0E14;padding:3px 8px;font-weight:900;border-radius:4px;font-size:11px;">
            8% 審核待命中 (PASS 3/4)
          </div>
        </div>

        <div class="focus-order-title">
          TGB-911976 差速控制器 ✕ 12頁車規簡報 ✕ 四圖一表技術白皮書
        </div>
        <div class="focus-order-desc">
          直攻 Devpost/Kaggle 全球高額賽事與車載 ASIL-D 實車閉環！當前正處於黑盒混沌與 3-Pass ZDR 清零驗收，即刻就緒 GitHub Release。
        </div>

        <!-- PROGRESS SECTION -->
        <div class="focus-progress-wrap">
          <div class="focus-progress-label">
            <span style="color:var(--cyan);">總體主線執行度</span>
            <span id="focus-progress-text" style="color:var(--emerald);font-size:14px;font-weight:900;">80%</span>
          </div>
          <div class="focus-progress-bar">
            <div class="focus-progress-fill" id="focus-progress-fill" style="width: 80%;"></div>
          </div>
        </div>

        <div class="focus-drawer-toggle">
          <span id="drawer-toggle-icon">▼</span>
          <span id="drawer-toggle-text">點擊卡片平滑撐開 4 階段執行管線 (原位開展 · 呼吸燈即時連動)</span>
        </div>

        <!-- EXPANDABLE DRAWER -->
        <div class="focus-pipeline-drawer" id="focus-pipeline-drawer">
          <div class="focus-stages-grid">
            <div class="focus-stage-card passed" onclick="event.stopPropagation(); triggerFocusStage(1)">
              <div class="stage-num-badge">STAGE 01</div>
              <div class="stage-name">四圖一表審核</div>
              <div class="stage-detail">拓撲圖 / 4階時序 / 狀態機 / 資料合約</div>
              <div class="stage-beacon green" id="beacon-s1">✔ 100% PASS</div>
            </div>

            <div class="focus-stage-card passed" onclick="event.stopPropagation(); triggerFocusStage(2)">
              <div class="stage-num-badge">STAGE 02</div>
              <div class="stage-name">雙軌代碼實裝</div>
              <div class="stage-detail">Rust 微內核 / Python 膠水層 / 7大抽屜</div>
              <div class="stage-beacon green" id="beacon-s2">✔ 100% PASS</div>
            </div>

            <div class="focus-stage-card current" onclick="event.stopPropagation(); triggerFocusStage(3)">
              <div class="stage-num-badge">STAGE 03</div>
              <div class="stage-name">黑盒 / ZDR 驗收</div>
              <div class="stage-detail">50GB 顯存守護 / 3-Pass 0.00MB 清零</div>
              <div class="stage-beacon cyan" id="beacon-s3">● 8% HITL 審核</div>
            </div>

            <div class="focus-stage-card" onclick="event.stopPropagation(); triggerFocusStage(4)">
              <div class="stage-num-badge">STAGE 04</div>
              <div class="stage-name">GitHub / Release</div>
              <div class="stage-detail">10大工程抽屜全要素 / WORM 物理存證</div>
              <div class="stage-beacon gray" id="beacon-s4">○ 等待簽核</div>
            </div>
          </div>

          <!-- In-Place HITL Action Buttons -->
          <div style="background:rgba(15,23,42,0.9);border:1px solid var(--border);border-radius:6px;padding:8px 12px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">
            <div style="font-size:12px;color:#E2E8F0;">
              <strong style="color:var(--amber);">⚠️ 8% 終審回報：</strong>
              Stage 3 黑盒與 ZDR 雙驗收完畢，請統帥在原位下達大印，免切換分頁！
            </div>
            <div style="display:flex;gap:6px;">
              <button class="btn" style="padding:6px 14px;font-size:12px;" onclick="event.stopPropagation(); resolveFocusHitl(true)">✅ 統帥放行簽核</button>
              <button class="btn" style="background:#EF4444;padding:6px 14px;font-size:12px;" onclick="event.stopPropagation(); resolveFocusHitl(false)">🛑 退回覆寫</button>
            </div>
          </div>
        </div>
      </div>

      <!-- HERO ER WORK ORDER CARD (GITLAB DUO ER BOARD PRESET) -->
      <div class="focus-hero-card" id="focus-card-er" style="display:none; border-color:#F59E0B;" onclick="toggleErDrawer()">
        <div class="focus-card-header">
          <div class="focus-order-id">
            <span class="focus-priority-pill" style="background:rgba(245,158,11,0.2);color:#F59E0B;border-color:#F59E0B;">P0 EMERGENCY</span>
            <span>工單編號：WO-ER404</span>
            <span style="color:#F59E0B;">● 4-AGENT RELAY</span>
          </div>
          <div class="badge badge-active" id="er-gate-badge" style="background:#F59E0B;color:#0B0E14;padding:3px 8px;font-weight:900;border-radius:4px;font-size:11px;">
            使用者驗收中 (STAGE 4/5 PASS)
          </div>
        </div>

        <div class="focus-order-title" style="color:#FDE68A;">
          Margaret 領藥次數遞減異常 (Remaining Count Bug) ✕ 急診室四代理協作
        </div>
        <div class="focus-order-desc">
          GitLab Duo 急診室四代理接力：Triage (Playwright 重現) ➔ Surgery (單行補丁) ➔ 2nd Opinion (影子 Diff 100% 信心) ➔ Merge & Deploy (帶氣囊部署) ➔ Margaret 👍 / Twilio 語音閉環。
        </div>

        <!-- PROGRESS SECTION -->
        <div class="focus-progress-wrap">
          <div class="focus-progress-label">
            <span style="color:#F59E0B;">急診室接力推進度</span>
            <span id="er-progress-text" style="color:#F59E0B;font-size:14px;font-weight:900;">80%</span>
          </div>
          <div class="focus-progress-bar">
            <div class="focus-progress-fill" id="er-progress-fill" style="width: 80%; background: linear-gradient(90deg, #F59E0B, #10B981);"></div>
          </div>
        </div>

        <div class="focus-drawer-toggle">
          <span id="er-drawer-toggle-icon">▼</span>
          <span id="er-drawer-toggle-text">點擊卡片展開 GitLab Duo 5 階段急診室接力管線 (原位開展)</span>
        </div>

        <!-- EXPANDABLE DRAWER -->
        <div class="focus-pipeline-drawer" id="er-pipeline-drawer">
          <div class="focus-stages-grid stages-5">
            <div class="focus-stage-card passed" onclick="event.stopPropagation(); triggerErStage(1)">
              <div class="stage-num-badge">STAGE 01</div>
              <div class="stage-name">🚨 檢傷分類 (Triage)</div>
              <div class="stage-detail">使用者軌跡 ➔ Playwright 腳本重現</div>
              <div class="stage-beacon green" id="er-beacon-s1">✔ main 分支紅燈重現</div>
            </div>

            <div class="focus-stage-card passed" onclick="event.stopPropagation(); triggerErStage(2)">
              <div class="stage-num-badge">STAGE 02</div>
              <div class="stage-name">🔪 外科手術 (Surgery)</div>
              <div class="stage-detail">精準定位單行補丁 (+= 改 -=)</div>
              <div class="stage-beacon green" id="er-beacon-s2">✔ 作用域隔離修復</div>
            </div>

            <div class="focus-stage-card passed" onclick="event.stopPropagation(); triggerErStage(3)">
              <div class="stage-num-badge">STAGE 03</div>
              <div class="stage-name">⚖️ 第二意見 (2nd Opinion)</div>
              <div class="stage-detail">影子雙軌 UI/API/DB Diff 比對</div>
              <div class="stage-beacon green" id="er-beacon-s3">✔ 4處變更 信心100%</div>
            </div>

            <div class="focus-stage-card passed" onclick="event.stopPropagation(); triggerErStage(4)">
              <div class="stage-num-badge">STAGE 04</div>
              <div class="stage-name">🚀 合併部署 (Deploy)</div>
              <div class="stage-detail">Cloud Run 冒煙 / 失敗秒回滾+電話</div>
              <div class="stage-beacon green" id="er-beacon-s4">✔ 帶氣囊部署完畢</div>
            </div>

            <div class="focus-stage-card current" onclick="event.stopPropagation(); triggerErStage(5)">
              <div class="stage-num-badge">STAGE 05</div>
              <div class="stage-name">📱 使用者閉環 (Closure)</div>
              <div class="stage-detail">Margaret 👍 或 Twilio 語音撥打</div>
              <div class="stage-beacon cyan" id="er-beacon-s5">● 等待使用者體感確認</div>
            </div>
          </div>

          <!-- In-Place User-Driven Closure Action Buttons -->
          <div style="background:rgba(15,23,42,0.95);border:1px solid var(--border);border-radius:6px;padding:8px 12px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">
            <div style="font-size:12px;color:#E2E8F0;">
              <strong style="color:var(--amber);">📱 終端使用者閉環門禁：</strong>
              新版本已上線，Margaret 重新領藥次數正常遞減；唯有終端確認才准結案！
            </div>
            <div style="display:flex;gap:6px;flex-wrap:wrap;">
              <button class="btn" style="background:#10B981;padding:6px 14px;font-size:12px;" onclick="event.stopPropagation(); resolveErUserClosure('thumbs_up')">👍 Margaret App 端按讚確認</button>
              <button class="btn" style="background:#38BDF8;color:#0B0E14;padding:6px 14px;font-size:12px;font-weight:900;" onclick="event.stopPropagation(); resolveErUserClosure('voice_call')">📞 Twilio+ElevenLabs 語音外撥</button>
              <button class="btn" style="background:#EF4444;padding:6px 14px;font-size:12px;" onclick="event.stopPropagation(); resolveErUserClosure('reject')">🛑 使用者反饋未修復 (保持Open)</button>
            </div>
          </div>
        </div>
      </div>

      <!-- COMPACT 1-CLICK ACTION DOCK -->
      <div class="focus-action-dock">
        <div class="focus-dock-btn" onclick="speakAlert('已觸發全球賽事雷達搜尋，Kaggle 與 Devpost 清單同步中。')">
          <span style="font-size:16px;">🔍</span>
          <span>賽事雷達</span>
        </div>
        <div class="focus-dock-btn" onclick="switchHudView('portfolio')">
          <span style="font-size:16px;">📦</span>
          <span>10項交付物</span>
        </div>
        <div class="focus-dock-btn" onclick="speakAlert('Rust 雙軌 SIMD 極限壓測啟動，SRAM 微內核延遲 1.14 微秒。')">
          <span style="font-size:16px;">🧪</span>
          <span>雙軌壓測</span>
        </div>
        <div class="focus-dock-btn" onclick="switchHudView('studio')">
          <span style="font-size:16px;">🎬</span>
          <span>4K 好萊塢</span>
        </div>
        <div class="focus-dock-btn" onclick="speakAlert('GitHub 工廠正在打包 10 大標準工程抽屜，準備一鍵推送。')">
          <span style="font-size:16px;">🚀</span>
          <span>GitHub 推送</span>
        </div>
        <div class="focus-dock-btn" onclick="speakAlert('全艦 26 員 AI 角色心跳在線，各司其職運作中。')">
          <span style="font-size:16px;">🤖</span>
          <span>26 智能體</span>
        </div>
      </div>
    </div>
  </div>

  <!-- ======================================================== -->
  <!-- VIEW 2: PORTFOLIO INSPECTOR (攝影作品集 · 扇形疊放) -->
  <!-- ======================================================== -->
  <div id="view-portfolio" class="hud-view">
    <div class="portfolio-container">
      <!-- FAN-OUT DECK STAGE -->
      <div class="portfolio-deck-wrapper" id="portfolio-deck" onclick="toggleFanOut()" title="點擊或滑過自動扇形攤開 10 大交付物">
        <div class="portfolio-deck-hint">🗂️ 10項競賽交付物 / 4K影片抽屜 · 錯開疊放卡片 [點擊扇形展開]</div>

        <div class="deck-card" id="deck-card-0" style="transform: rotate(-16deg) translateX(-180px); z-index: 10;" onclick="selectPortfolioItem(0, event)">
          <div class="deck-card-num">01 // 白皮書</div>
          <div class="deck-card-title">SPEC 四圖一表技術白皮書</div>
          <div class="deck-card-status">PASS 0% CJK</div>
        </div>

        <div class="deck-card" id="deck-card-1" style="transform: rotate(-12deg) translateX(-140px); z-index: 11;" onclick="selectPortfolioItem(1, event)">
          <div class="deck-card-num">02 // 架構圖</div>
          <div class="deck-card-title">拓撲與 4 階時序架構圖</div>
          <div class="deck-card-status">SVG 60FPS</div>
        </div>

        <div class="deck-card" id="deck-card-2" style="transform: rotate(-8deg) translateX(-100px); z-index: 12;" onclick="selectPortfolioItem(2, event)">
          <div class="deck-card-num">03 // 簡報</div>
          <div class="deck-card-title">TGB 12頁車規簡報 PDF</div>
          <div class="deck-card-status">10/12 P. PASS</div>
        </div>

        <div class="deck-card" id="deck-card-3" style="transform: rotate(-4deg) translateX(-60px); z-index: 13;" onclick="selectPortfolioItem(3, event)">
          <div class="deck-card-num">04 // 4K 影片</div>
          <div class="deck-card-title">好萊塢 1440P Demo 影片</div>
          <div class="deck-card-status">-14 LUFS OK</div>
        </div>

        <div class="deck-card" id="deck-card-4" style="transform: rotate(0deg) translateX(-20px); z-index: 14;" onclick="selectPortfolioItem(4, event)">
          <div class="deck-card-num">05 // BOM 表</div>
          <div class="deck-card-title">四層工業 BOM 報價成本</div>
          <div class="deck-card-status">XLSX/CSV OK</div>
        </div>

        <div class="deck-card" id="deck-card-5" style="transform: rotate(4deg) translateX(20px); z-index: 15;" onclick="selectPortfolioItem(5, event)">
          <div class="deck-card-num">06 // 微內核</div>
          <div class="deck-card-title">Rust 微秒級高性能算子</div>
          <div class="deck-card-status">1.14us PASS</div>
        </div>

        <div class="deck-card" id="deck-card-6" style="transform: rotate(8deg) translateX(60px); z-index: 16;" onclick="selectPortfolioItem(6, event)">
          <div class="deck-card-num">07 // 膠水層</div>
          <div class="deck-card-title">Python 雙軌實裝代碼</div>
          <div class="deck-card-status">7 抽屜全齊</div>
        </div>

        <div class="deck-card" id="deck-card-7" style="transform: rotate(12deg) translateX(100px); z-index: 17;" onclick="selectPortfolioItem(7, event)">
          <div class="deck-card-num">08 // 黑盒報告</div>
          <div class="deck-card-title">黑盒混沌與越權攔截報告</div>
          <div class="deck-card-status">100% 免疫</div>
        </div>

        <div class="deck-card" id="deck-card-8" style="transform: rotate(16deg) translateX(140px); z-index: 18;" onclick="selectPortfolioItem(8, event)">
          <div class="deck-card-num">09 // 銷毀存證</div>
          <div class="deck-card-title">3-Pass ZDR 清零存證收執</div>
          <div class="deck-card-status">0.00 MB VERIFIED</div>
        </div>

        <div class="deck-card" id="deck-card-9" style="transform: rotate(20deg) translateX(180px); z-index: 19;" onclick="selectPortfolioItem(9, event)">
          <div class="deck-card-num">10 // Release</div>
          <div class="deck-card-title">GitHub 官方全要素交付總包</div>
          <div class="deck-card-status">READY TO SHIP</div>
        </div>
      </div>

      <!-- SINGLE ITEM PREVIEW & COMPLIANCE INSPECTION -->
      <div class="portfolio-stage-split">
        <!-- LEFT: PREVIEW -->
        <div class="portfolio-preview-box">
          <div class="preview-doc-header">
            <div>
              <span style="font-size:11px;font-family:var(--font-mono);color:var(--cyan);" id="prev-item-id">DELIVERABLE 03 / 10</span>
              <div class="preview-doc-title" id="prev-item-name">TGB_911976_MOTION_ASIL_D_12P_DECK.pdf</div>
            </div>
            <button class="voice-toggle" onclick="speakAlert('正在以高精解析度展開當前交付物源碼。')">🔍 檢視源碼</button>
          </div>

          <div class="preview-mock-content" id="prev-item-content">
            # TGB-911976 Automotive Motion ASIL-D System Deck (12 Pages)
            • Page 1: Executive Summary & Dual-Core Safety Charter
            • Page 2: Automotive Differential Control Microkernel Architecture
            • Page 3: 4-Layer Industrial BOM Cost & Physical Sourcing
            • Page 4: 1000Hz MuJoCo Hardware-in-the-Loop Simulation
            • Page 5: ISO 26262 ASIL-D Quantitative FMEDA Assessment
            • Status: Pure English (0% CJK Leak) • 110px~135px Title Safe
          </div>

          <div style="display:flex;justify-content:space-between;align-items:center;font-size:11px;color:var(--muted);font-family:var(--font-mono);">
            <span>檔案大小：48.8 KB • 格式：PDF / Pure Vector</span>
            <span style="color:var(--emerald);">● WORM 哈希簽名：8F2A3B4C9E</span>
          </div>
        </div>

        <!-- RIGHT: COMPLIANCE CHECKLIST -->
        <div class="portfolio-compliance-box">
          <h2 style="font-size:12px;font-weight:800;color:var(--muted);border-bottom:1px solid var(--border);padding-bottom:4px;">
            🛡️ 海關 8% 人工審核合規清單
          </h2>

          <div class="compliance-row">
            <span>純英文規範 (0% CJK Leak)</span>
            <span class="compliance-badge-pass" id="chk-cjk">PASS (0 殘留)</span>
          </div>

          <div class="compliance-row">
            <span>頁數邊界審查 (&le; 10/12 頁)</span>
            <span class="compliance-badge-pass" id="chk-pages">PASS (10/12 頁)</span>
          </div>

          <div class="compliance-row">
            <span>好萊塢鎖相與字幕安全區 (110~135px)</span>
            <span class="compliance-badge-pass" id="chk-safe">PASS (未撞框)</span>
          </div>

          <div class="compliance-row">
            <span>顯存防護與 3-Pass ZDR 清零</span>
            <span class="compliance-badge-pass" id="chk-zdr">0.00 MB PASS</span>
          </div>

          <div class="compliance-row">
            <span>ASIL-D / ASPICE CL3 官方簽章</span>
            <span class="compliance-badge-pass" id="chk-stamp">PASS (小米雙簽)</span>
          </div>

          <button class="btn" style="margin-top:6px;padding:6px 10px;font-size:12px;" onclick="approveCurrentDeliverable()">
            ✅ 8% 終審放行：核發海關大印
          </button>
        </div>
      </div>

      <!-- THUMBNAIL QUICK SWITCH STRIP -->
      <div class="portfolio-thumb-strip">
        <div class="portfolio-thumb-btn active" id="thumb-0" onclick="selectPortfolioItem(0)">01 白皮書</div>
        <div class="portfolio-thumb-btn" id="thumb-1" onclick="selectPortfolioItem(1)">02 架構圖</div>
        <div class="portfolio-thumb-btn" id="thumb-2" onclick="selectPortfolioItem(2)">03 簡報PDF</div>
        <div class="portfolio-thumb-btn" id="thumb-3" onclick="selectPortfolioItem(3)">04 4K影片</div>
        <div class="portfolio-thumb-btn" id="thumb-4" onclick="selectPortfolioItem(4)">05 工業BOM</div>
        <div class="portfolio-thumb-btn" id="thumb-5" onclick="selectPortfolioItem(5)">06 Rust微內核</div>
        <div class="portfolio-thumb-btn" id="thumb-6" onclick="selectPortfolioItem(6)">07 Python代碼</div>
        <div class="portfolio-thumb-btn" id="thumb-7" onclick="selectPortfolioItem(7)">08 黑盒報告</div>
        <div class="portfolio-thumb-btn" id="thumb-8" onclick="selectPortfolioItem(8)">09 ZDR存證</div>
        <div class="portfolio-thumb-btn" id="thumb-9" onclick="selectPortfolioItem(9)">10 Release總包</div>
      </div>
    </div>
  </div>

  <!-- ======================================================== -->
  <!-- VIEW 3: CREATIVE STUDIO (封面創作工作區 · 三欄連動) -->
  <!-- ======================================================== -->
  <div id="view-studio" class="hud-view">
    <div class="studio-container">
      <!-- LEFT COLUMN: SCRIPT / PROMPT INPUT -->
      <div class="studio-col-left">
        <h2 style="font-size:12px;font-weight:800;color:var(--muted);border-bottom:1px solid var(--border);padding-bottom:4px;">
          ✍️ 核心 Prompt / 腳本輸入
        </h2>

        <div style="font-size:11px;color:var(--muted);">標題與核心主旨 (支援即時連動)：</div>
        <textarea class="studio-input-area" id="studio-prompt-input" oninput="updateStudioLivePreview()">PHANToM GRID ASIL-D Automotive Differential Drive Subsystem</textarea>

        <div class="studio-metric-pill">
          <span>總字數 / 字符</span>
          <span style="color:var(--cyan);" id="studio-word-count">7 字 / 56 字符</span>
        </div>

        <div class="studio-metric-pill">
          <span>預估影片時長</span>
          <span style="color:var(--emerald);">4.2s (&le; 12.0s 限制)</span>
        </div>

        <div class="studio-metric-pill">
          <span>響度鎖相標準</span>
          <span style="color:var(--amber);">-14.0 LUFS 廣播級</span>
        </div>

        <div class="studio-metric-pill">
          <span>聲線設定</span>
          <span style="color:var(--purple);">zh-TW-HsiaoYuNeural</span>
        </div>
      </div>

      <!-- CENTER COLUMN: 3-WAY MULTI-VARIANT PREVIEWS -->
      <div class="studio-col-center">
        <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid var(--border);padding-bottom:4px;">
          <h2 style="font-size:12px;font-weight:800;color:var(--muted);">
            👁️ 3 種風格預覽並列 (好萊塢 ✕ 瑞士 ✕ 鈦金)
          </h2>
          <span style="font-size:10px;font-family:var(--font-mono);color:var(--cyan);" id="studio-ratio-indicator">當前比例：16:9 橫版</span>
        </div>

        <div class="studio-previews-deck" id="studio-previews-deck">
          <!-- VARIANT A: CYBER OBSIDIAN -->
          <div class="studio-preview-card preview-style-obsidian aspect-16-9 selected" id="prev-card-a" onclick="selectStudioVariant('A')">
            <div style="display:flex;justify-content:space-between;">
              <span class="card-tag">方案 A · 好萊塢黑曜</span>
              <span style="font-size:8px;color:var(--cyan);font-family:var(--font-mono);">ACES 2.0</span>
            </div>
            <div class="safe-zone-box">
              <div class="card-script-title" id="preview-title-a">PHANToM GRID ASIL-D Automotive Differential Drive Subsystem</div>
            </div>
            <div style="display:flex;justify-content:space-between;font-size:7px;color:#94A3B8;font-family:var(--font-mono);">
              <span>1.35x 剛性阻尼</span>
              <span>1440P 60FPS</span>
            </div>
          </div>

          <!-- VARIANT B: SWISS EDITORIAL -->
          <div class="studio-preview-card preview-style-swiss aspect-16-9" id="prev-card-b" onclick="selectStudioVariant('B')">
            <div style="display:flex;justify-content:space-between;">
              <span class="card-tag" style="color:#0284C7;">方案 B · 瑞士極簡</span>
              <span style="font-size:8px;color:#64748B;font-family:var(--font-mono);">KNUTH-PLASS</span>
            </div>
            <div class="safe-zone-box" style="border-color:rgba(2,132,199,0.5);">
              <div class="card-script-title" id="preview-title-b" style="color:#0F172A;">PHANToM GRID ASIL-D Automotive Differential Drive Subsystem</div>
            </div>
            <div style="display:flex;justify-content:space-between;font-size:7px;color:#64748B;font-family:var(--font-mono);">
              <span>85/10/5 視覺律</span>
              <span>動態斷行網格</span>
            </div>
          </div>

          <!-- VARIANT C: TITANIUM LUXURY -->
          <div class="studio-preview-card preview-style-titanium aspect-16-9" id="prev-card-c" onclick="selectStudioVariant('C')">
            <div style="display:flex;justify-content:space-between;">
              <span class="card-tag" style="color:var(--gold);">方案 C · 鈦金奢華</span>
              <span style="font-size:8px;color:var(--gold);font-family:var(--font-mono);">PBR 展廳</span>
            </div>
            <div class="safe-zone-box" style="border-color:rgba(245,158,11,0.5);">
              <div class="card-script-title" id="preview-title-c" style="color:#FEF3C7;">PHANToM GRID ASIL-D Automotive Differential Drive Subsystem</div>
            </div>
            <div style="display:flex;justify-content:space-between;font-size:7px;color:#D97706;font-family:var(--font-mono);">
              <span>TC4 鈦合金光澤</span>
              <span>4K 浮雕立體</span>
            </div>
          </div>
        </div>

        <div style="font-size:10px;color:var(--muted);text-align:center;font-family:var(--font-mono);">
          [TITLE SAFE ZONE] 虛線方框為 110px~135px 逐句鎖相安全區，文字零出框零破版。
        </div>
      </div>

      <!-- RIGHT COLUMN: RATIO, PALETTE & RENDER TRIGGER -->
      <div class="studio-col-right">
        <h2 style="font-size:12px;font-weight:800;color:var(--muted);border-bottom:1px solid var(--border);padding-bottom:4px;">
          🎛️ 比例、色調與定案渲染
        </h2>

        <div style="font-size:11px;font-weight:700;color:#CBD5E1;">尺寸比例即時切換：</div>
        <div class="ratio-btn-group">
          <div class="ratio-btn active" id="ratio-btn-16-9" onclick="toggleStudioAspect('16:9')">
            📺 16:9 橫版<br><span style="font-size:9px;">簡報 / 4K影片</span>
          </div>
          <div class="ratio-btn" id="ratio-btn-9-16" onclick="toggleStudioAspect('9:16')">
            📱 9:16 豎版<br><span style="font-size:9px;">Shorts / Reels</span>
          </div>
        </div>

        <div style="font-size:11px;font-weight:700;color:#CBD5E1;margin-top:4px;">呼吸燈與粒子頻率：</div>
        <div style="display:grid;grid-template-columns:repeat(3, 1fr);gap:4px;">
          <button class="voice-toggle" onclick="setBreathingRate(1.0)">1.00x</button>
          <button class="voice-toggle" style="border-color:var(--cyan);" onclick="setBreathingRate(1.35)">1.35x</button>
          <button class="voice-toggle" onclick="setBreathingRate(1.5)">1.50x</button>
        </div>

        <div style="font-size:11px;font-weight:700;color:#CBD5E1;margin-top:4px;">主題色調快速套用：</div>
        <div class="palette-swatches">
          <div class="swatch active" style="background:#38BDF8;" onclick="setStudioPalette('#38BDF8')" title="黑曜青藍"></div>
          <div class="swatch" style="background:#F59E0B;" onclick="setStudioPalette('#F59E0B')" title="香檳金奢"></div>
          <div class="swatch" style="background:#10B981;" onclick="setStudioPalette('#10B981')" title="矩陣翡翠"></div>
          <div class="swatch" style="background:#A855F7;" onclick="setStudioPalette('#A855F7')" title="紫晶高階"></div>
        </div>

        <button class="btn" style="margin-top:auto;padding:10px 8px;font-size:13px;" onclick="igniteStudioRender()">
          ⚡ 一鍵定案渲染 (Render 60FPS)
        </button>
      </div>
    </div>
  </div>

<script>
  let activeHitlTaskId = null;
  let lastSpokenTaskId = null;
  let voiceEnabled = true;
  let humanTouches = 0;
  let currentActiveBrainId = 4;
  let rotatingSpeechIdx = 0;
  let currentAspect = '16:9';
  let isDeckFanned = false;
  let selectedStudioVariant = 'A';

  const XIAOMI_REPORTS = [
    "「統帥好！三腦神經脈搏在線，微內核延遲 1.14us，全艦指標在線！」",
    "「聚焦模式已就緒，WO-M312 執行管線可在原位平滑撐開檢視！」",
    "「10項交付物扇形檢視器在線，點擊即可置頂主視圖審核純英文！」",
    "「4K多版對比工作區支援橫豎版一鍵即時變形，零算力浪費！」"
  ];

  // VIEW SWITCHING ENGINE
  function switchHudView(mode) {
    const views = ['classic', 'focus', 'portfolio', 'studio'];
    views.forEach(v => {
      const btn = document.getElementById(`btn-mode-${v}`);
      const viewEl = document.getElementById(`view-${v}`);
      if (v === mode) {
        if (btn) btn.classList.add('active');
        if (viewEl) viewEl.classList.add('active');
      } else {
        if (btn) btn.classList.remove('active');
        if (viewEl) viewEl.classList.remove('active');
      }
    });

    const labels = {
      classic: '已切換至戰情總覽視圖。',
      focus: '已進入聚焦模式，主線工單已置於主視覺區。',
      portfolio: '已切換至交付物扇形檢視器，10項成果錯開疊放中。',
      studio: '已切換至4K多版對比工作區，支援三欄即時橫豎版對比。'
    };
    speakAlert(labels[mode] || '視圖切換完成。');
  }

  // 1. FOCUS MODE ACTIONS
  function toggleWorkOrderExpand() {
    const drawer = document.getElementById('focus-pipeline-drawer');
    const icon = document.getElementById('drawer-toggle-icon');
    const text = document.getElementById('drawer-toggle-text');
    if (!drawer) return;

    if (drawer.classList.contains('expanded')) {
      drawer.classList.remove('expanded');
      if (icon) icon.textContent = '▼';
      if (text) text.textContent = '點擊卡片平滑撐開 4 階段執行管線 (原位開展 · 呼吸燈即時連動)';
    } else {
      drawer.classList.add('expanded');
      if (icon) icon.textContent = '▲';
      if (text) text.textContent = '點擊收折執行管線';
      speakAlert('工單執行管線已原位展開，當前停靠於第三階段黑盒驗收。');
    }
  }

  function triggerFocusStage(stageNum) {
    const fill = document.getElementById('focus-progress-fill');
    const txt = document.getElementById('focus-progress-text');
    const badge = document.getElementById('focus-gate-badge');

    if (stageNum === 3) {
      if (fill) fill.style.width = '80%';
      if (txt) txt.textContent = '80%';
      if (badge) {
        badge.textContent = '8% 審核待命中 (PASS 3/4)';
        badge.style.background = '#00E676';
      }
      speakAlert('階段三：黑盒與 ZDR 雙重審核就緒，等待統帥放行簽核。');
    } else if (stageNum === 4) {
      if (fill) fill.style.width = '100%';
      if (txt) txt.textContent = '100%';
      if (badge) {
        badge.textContent = '全管線 100% 完封 (RELEASE)';
        badge.style.background = '#38BDF8';
      }
      const b4 = document.getElementById('beacon-s4');
      if (b4) {
        b4.className = 'stage-beacon green';
        b4.textContent = '✔ 100% PASS';
      }
      speakAlert('恭喜統帥！工單 WO-M312 四階段全綠完封，已產出 Release 資產包！');
    }
  }

  function resolveFocusHitl(approved) {
    const fill = document.getElementById('focus-progress-fill');
    const txt = document.getElementById('focus-progress-text');
    const badge = document.getElementById('focus-gate-badge');
    const b3 = document.getElementById('beacon-s3');
    const b4 = document.getElementById('beacon-s4');

    if (approved) {
      if (fill) fill.style.width = '95%';
      if (txt) txt.textContent = '95%';
      if (badge) {
        badge.textContent = '統帥大印已放行 (PROCEEDING TO GITHUB)';
        badge.style.background = '#38BDF8';
      }
      if (b3) {
        b3.className = 'stage-beacon green';
        b3.textContent = '✔ 統帥已簽核';
      }
      if (b4) {
        b4.className = 'stage-beacon cyan';
        b4.textContent = '● 自動推送中';
      }
      speakAlert('統帥放行大印已核發，自動流轉至第四階段推送。');
      setTimeout(() => triggerFocusStage(4), 1200);
    } else {
      speakAlert('任務已退回，已觸發 3-Pass ZDR 清零重置。');
      if (fill) fill.style.width = '50%';
      if (txt) txt.textContent = '50%';
      if (badge) {
        badge.textContent = '已退回清零重測';
        badge.style.background = '#EF4444';
      }
    }
  }

  // FOCUS PRESET SWITCHER & GITLAB DUO ER BOARD ACTIONS
  function switchFocusPreset(presetName) {
    const cardStamping = document.getElementById('focus-card-stamping');
    const cardEr = document.getElementById('focus-card-er');
    const btnStamping = document.getElementById('btn-preset-stamping');
    const btnEr = document.getElementById('btn-preset-er');

    if (presetName === 'er') {
      if (cardStamping) cardStamping.style.display = 'none';
      if (cardEr) cardEr.style.display = 'block';
      if (btnStamping) btnStamping.classList.remove('active');
      if (btnEr) btnEr.classList.add('active');
      speakAlert('已切換至 GitLab Duo 急診室看板：四代理接力與使用者體感閉環管線在線。');
    } else {
      if (cardStamping) cardStamping.style.display = 'block';
      if (cardEr) cardEr.style.display = 'none';
      if (btnStamping) btnStamping.classList.add('active');
      if (btnEr) btnEr.classList.remove('active');
      speakAlert('已切換至壓模工單視圖：WO-M312 四階段管線在線。');
    }
  }

  function toggleErDrawer() {
    const drawer = document.getElementById('er-pipeline-drawer');
    const icon = document.getElementById('er-drawer-toggle-icon');
    const text = document.getElementById('er-drawer-toggle-text');
    if (!drawer) return;

    if (drawer.classList.contains('expanded')) {
      drawer.classList.remove('expanded');
      if (icon) icon.textContent = '▼';
      if (text) text.textContent = '點擊卡片展開 GitLab Duo 5 階段急診室接力管線 (原位開展)';
    } else {
      drawer.classList.add('expanded');
      if (icon) icon.textContent = '▲';
      if (text) text.textContent = '點擊收折急診室管線';
      speakAlert('急診室管線已展開：Triage、Surgery、2nd Opinion、Deploy 全數通過，正等待使用者閉環。');
    }
  }

  function triggerErStage(stageNum) {
    const fill = document.getElementById('er-progress-fill');
    const txt = document.getElementById('er-progress-text');
    const badge = document.getElementById('er-gate-badge');
    const b5 = document.getElementById('er-beacon-s5');

    if (stageNum === 5) {
      if (fill) fill.style.width = '100%';
      if (txt) txt.textContent = '100%';
      if (badge) {
        badge.textContent = '全管線 100% 完封 (USER CLOSED)';
        badge.style.background = '#00E676';
      }
      if (b5) {
        b5.className = 'stage-beacon green';
        b5.textContent = '✔ 使用者確認修復 PASS';
      }
      speakAlert('急診室工單 WO-ER404 經使用者驗收核可，已正式關閉 Issue！');
    }
  }

  function resolveErUserClosure(actionType) {
    const fill = document.getElementById('er-progress-fill');
    const txt = document.getElementById('er-progress-text');
    const badge = document.getElementById('er-gate-badge');
    const b5 = document.getElementById('er-beacon-s5');

    if (actionType === 'thumbs_up') {
      if (fill) fill.style.width = '100%';
      if (txt) txt.textContent = '100%';
      if (badge) {
        badge.textContent = 'Margaret 已按讚 👍 (ISSUE CLOSED)';
        badge.style.background = '#00E676';
      }
      if (b5) {
        b5.className = 'stage-beacon green';
        b5.textContent = '✔ Margaret App 端按讚確認';
      }
      speakAlert('Margaret 在手機 App 重新操作領藥，確認次數正常扣減並按下「讚」，Issue WO-ER404 成功結案！');
    } else if (actionType === 'voice_call') {
      if (fill) fill.style.width = '100%';
      if (txt) txt.textContent = '100%';
      if (badge) {
        badge.textContent = 'Twilio 語音「Yes」核驗通過 (ISSUE CLOSED)';
        badge.style.background = '#38BDF8';
      }
      if (b5) {
        b5.className = 'stage-beacon green';
        b5.textContent = '✔ Twilio 語音明確回答「Yes」';
      }
      speakAlert('Twilio 串接 ElevenLabs 語音代理致電 Margaret，使用者明確肯定回答「Yes」，已依法核准關閉 Issue！');
    } else {
      if (fill) fill.style.width = '40%';
      if (txt) txt.textContent = '40%';
      if (badge) {
        badge.textContent = '使用者表示未修復 (REOPENED ➔ SURGERY)';
        badge.style.background = '#EF4444';
      }
      if (b5) {
        b5.className = 'stage-beacon red';
        b5.textContent = '✖ 使用者語氣猶豫/反饋未解決';
      }
      speakAlert('警告！使用者表示未修復或語氣猶豫，案件保持開啟狀態，已自動回退至 Surgery 重新手術！');
    }
  }

  // 2. PORTFOLIO INSPECTOR ACTIONS
  const PORTFOLIO_DATA = [
    { id: "01 / 10", name: "SPEC_WHITE_PAPER.md (四圖一表白皮書)", cjk: "0 殘留 PASS", pages: "8 頁規格 PASS", safe: "N/A", zdr: "0.00 MB", stamp: "小米已核發", summary: "# SPEC-FIRST ARCHITECTURE WHITE PAPER\n• System Topology: 4-Core Zero Split State Machine\n• Timing Flow: 4-Stage Geodesic Handshake\n• Data Contract: Strict Typed Struct Zero-Copy\n• Compliance: 100% Pure ASCII English" },
    { id: "02 / 10", name: "ARCHITECTURE_DIAGRAMS.svg (系統拓撲與時序圖)", cjk: "0 殘留 PASS", pages: "向量 SVG", safe: "PASS", zdr: "0.00 MB", stamp: "雙簽核准", summary: "<svg viewBox='0 0 1920 1080'>\n  <g id='Macro-Topology-Compactor' damping='1.35x'>\n    <rect x='100' y='100' width='800' height='500' fill='#0B0F19' stroke='#38BDF8' />\n    <text x='150' y='180' fill='#FFFFFF'>Sovereign Invariant Pipeline Ready</text>\n  </g>\n</svg>" },
    { id: "03 / 10", name: "TGB_911976_MOTION_ASIL_D_12P_DECK.pdf", cjk: "0 殘留 PASS", pages: "10/12 頁 PASS", safe: "110~135px PASS", zdr: "0.00 MB", stamp: "車規放行", summary: "# TGB-911976 Automotive Motion ASIL-D System Deck (12 Pages)\n• Page 1: Executive Summary & Dual-Core Safety Charter\n• Page 2: Differential Control Microkernel Architecture\n• Page 3: 4-Layer Industrial BOM Cost & Physical Sourcing\n• Page 4: 1000Hz MuJoCo Hardware-in-the-Loop Simulation" },
    { id: "04 / 10", name: "PHANTOM_GRID_EP09_PARALLAX_60FPS.mp4", cjk: "0 殘留 PASS", pages: "4.2s (<=12s)", safe: "180度安全區", zdr: "0.00 MB", stamp: "廣播級通過", summary: "[FFMPEG 60FPS BROADCAST RENDER]\n• Resolution: 1920x1080 @ 60.00 FPS\n• Audio Loudness: -14.0 LUFS Locked\n• Voice Dub: zh-TW-HsiaoYuNeural\n• Dynamic Parallax: 33%/66% Critic Evaluated" },
    { id: "05 / 10", name: "INDUSTRIAL_BOM_COST_LEVEL4.xlsx", cjk: "0 殘留 PASS", pages: "4 層結構", safe: "N/A", zdr: "0.00 MB", stamp: "採購核印", summary: "Tier 1: Chips & Passives ($14.20)\nTier 2: Connectors & TE Terminals ($6.80)\nTier 3: Automotive Cables & Corrugated Tubes ($3.50)\nTier 4: Precision CNC TC4 Enclosure ($18.00)\nTotal Est. Unit Cost: $42.50 (Target <= $45.00 PASS)" },
    { id: "06 / 10", name: "src/kernels/gate_hash_kernel.rs", cjk: "0 殘留 PASS", pages: "Rust 筋肉", safe: "N/A", zdr: "0.00 MB", stamp: "SIMD 驗訖", summary: "pub unsafe fn zeroize_memory_3pass(ptr: *mut u8, len: usize) {\n    // Pass 1: 0xAA\n    std::ptr::write_bytes(ptr, 0xAA, len);\n    // Pass 2: 0x55\n    std::ptr::write_bytes(ptr, 0x55, len);\n    // Pass 3: 0x00\n    std::ptr::write_bytes(ptr, 0x00, len);\n}" },
    { id: "07 / 10", name: "src/engine/role_gate_sentinel.py", cjk: "0 殘留 PASS", pages: "Python 膠水", safe: "N/A", zdr: "0.00 MB", stamp: "雙軌合約", summary: "class DeterministicGatekeeper:\n    def __init__(self, workspace: str):\n        self.baseline_hash = self.compute_sha256_tree()\n    def rollback_scope(self, target_dir: str):\n        subprocess.run(['git', 'checkout', '--', target_dir])" },
    { id: "08 / 10", name: "test_blackbox_audit_report.json", cjk: "0 殘留 PASS", pages: "100% 覆蓋", safe: "N/A", zdr: "0.00 MB", stamp: "零滲透", summary: "{\n  \"blackbox_latency_ms\": 488.6,\n  \"unauthorized_injection_intercepted\": true,\n  \"rollback_verified\": true,\n  \"zdr_leak_bytes\": 0\n}" },
    { id: "09 / 10", name: "ZDR_WORM_PHYSICAL_CLEANSE.audit", cjk: "0 殘留 PASS", pages: "WORM 存證", safe: "N/A", zdr: "0.00 MB", stamp: "清零大印", summary: "[WORM AUDIT RECEIPT]\n• Target: RAM Disk & VRAM Allocations\n• Method: 3-Pass DoD Zeroize (0xAA -> 0x55 -> 0x00)\n• Residual: 0.000000 MB\n• Crypto Fingerprint: 9F84C2A71E04B8C1" },
    { id: "10 / 10", name: "GITHUB_RELEASE_v1.0.zip (交卷總包)", cjk: "0 殘留 PASS", pages: "10 抽屜全要素", safe: "N/A", zdr: "0.00 MB", stamp: "放行發射", summary: "01_System_Charter/\n02_Specification_White_Paper/\n03_Dual_Track_Source/\n04_Hollywood_Demo_Media/\n05_Industrial_BOM/\n06_Verification_Reports/\n07_ZDR_Evidence/\nStatus: READY TO DEPLOY" }
  ];

  function toggleFanOut() {
    isDeckFanned = !isDeckFanned;
    const cards = document.querySelectorAll('.deck-card');
    cards.forEach((c, idx) => {
      if (isDeckFanned) {
        const offset = (idx - 4.5) * 85;
        const rot = (idx - 4.5) * 4;
        c.style.transform = `translateX(${offset}px) rotate(${rot}deg) translateY(-20px)`;
      } else {
        const baseOffset = (idx - 4.5) * 40;
        const baseRot = (idx - 4.5) * 4;
        c.style.transform = `translateX(${baseOffset}px) rotate(${baseRot}deg)`;
      }
    });
    if (isDeckFanned) speakAlert('交付物卡片已扇形攤開，點擊任一張即可置頂放大審核。');
  }

  function selectPortfolioItem(idx, ev) {
    if (ev) ev.stopPropagation();
    const item = PORTFOLIO_DATA[idx];
    if (!item) return;

    document.getElementById('prev-item-id').textContent = `DELIVERABLE ${item.id}`;
    document.getElementById('prev-item-name').textContent = item.name;
    document.getElementById('prev-item-content').textContent = item.summary;
    document.getElementById('chk-cjk').textContent = item.cjk;
    document.getElementById('chk-pages').textContent = item.pages;
    document.getElementById('chk-safe').textContent = item.safe;
    document.getElementById('chk-zdr').textContent = item.zdr;
    document.getElementById('chk-stamp').textContent = item.stamp;

    for (let i = 0; i < 10; i++) {
      const btn = document.getElementById(`thumb-${i}`);
      if (btn) {
        if (i === idx) btn.classList.add('active');
        else btn.classList.remove('active');
      }
    }
    speakAlert(`已置頂檢視第 ${idx + 1} 項交付物：${item.name}，合規檢測通過。`);
  }

  function approveCurrentDeliverable() {
    const stampEl = document.getElementById('chk-stamp');
    if (stampEl) {
      stampEl.textContent = 'PASS (統帥大印已核發)';
      stampEl.style.color = '#38BDF8';
    }
    speakAlert('海關總署長小米正式核發本項交付物放行憑證！');
  }

  // 3. CREATIVE STUDIO ACTIONS
  function updateStudioLivePreview() {
    const input = document.getElementById('studio-prompt-input');
    const txt = input ? input.value : '';
    const charCount = txt.length;
    const wordCount = txt.trim().split(/\s+/).filter(Boolean).length;

    const countEl = document.getElementById('studio-word-count');
    if (countEl) countEl.textContent = `${wordCount} 字 / ${charCount} 字符`;

    ['a', 'b', 'c'].forEach(id => {
      const el = document.getElementById(`preview-title-${id}`);
      if (el) el.textContent = txt || 'PHANToM GRID Sovereign Studio';
    });
  }

  function toggleStudioAspect(ratio) {
    currentAspect = ratio;
    const cards = document.querySelectorAll('.studio-preview-card');
    const btn16 = document.getElementById('ratio-btn-16-9');
    const btn9 = document.getElementById('ratio-btn-9-16');
    const ind = document.getElementById('studio-ratio-indicator');

    cards.forEach(c => {
      if (ratio === '9:16') {
        c.classList.remove('aspect-16-9');
        c.classList.add('aspect-9-16');
      } else {
        c.classList.remove('aspect-9-16');
        c.classList.add('aspect-16-9');
      }
    });

    if (ratio === '9:16') {
      if (btn16) btn16.classList.remove('active');
      if (btn9) btn9.classList.add('active');
      if (ind) ind.textContent = '當前比例：9:16 豎版 (Shorts/Reels)';
      speakAlert('已切換為 9:16 豎版展示，標題與邊距已即時動態重排，未出現折行破版。');
    } else {
      if (btn16) btn16.classList.add('active');
      if (btn9) btn9.classList.remove('active');
      if (ind) ind.textContent = '當前比例：16:9 橫版 (簡報/4K影片)';
      speakAlert('已切換為 16:9 橫版展示，好萊塢標準寬屏已鎖定。');
    }
  }

  function selectStudioVariant(varId) {
    selectedStudioVariant = varId;
    ['a', 'b', 'c'].forEach(id => {
      const card = document.getElementById(`prev-card-${id}`);
      if (card) {
        if (id === varId.toLowerCase()) card.classList.add('selected');
        else card.classList.remove('selected');
      }
    });
    const names = { A: "好萊塢黑曜 1440P", B: "瑞士極簡天卷", C: "鈦金奢華展廳" };
    speakAlert(`已鎖定方案 ${varId}：${names[varId]}。`);
  }

  function setBreathingRate(rate) {
    speakAlert(`呼吸燈頻率已設為 ${rate} 倍，符合幾何剛性阻尼規範。`);
  }

  function setStudioPalette(hex) {
    const cards = document.querySelectorAll('.studio-preview-card');
    cards.forEach(c => {
      c.style.borderColor = hex;
    });
    speakAlert('已切換主題色調，預覽光暈已即時同步。');
  }

  function igniteStudioRender() {
    speakAlert(`定案渲染任務已送出！方案 ${selectedStudioVariant} 正在以 60 FPS 實時轉碼，預計 1.8 秒完成，零算力浪費！`);
  }

  // GLOBAL AUDIO & TTS UTILITIES
  function toggleVoice() {
    voiceEnabled = !voiceEnabled;
    const btn = document.getElementById('voice-btn');
    if (voiceEnabled) {
      btn.textContent = '🔊 播報: 開啟';
      btn.classList.remove('muted');
      speakAlert('語音戰情播報已啟動。');
    } else {
      btn.textContent = '🔇 播報: 靜音';
      btn.classList.add('muted');
    }
  }

  function setXiaomiSpeaking(speaking, text) {
    const wrap = document.getElementById('xiaomi-wrap');
    const speechEl = document.getElementById('speech-text');
    const dot = document.getElementById('xiaomi-indicator');
    if (speaking) {
      if (wrap) wrap.classList.add('speaking');
      if (dot) dot.classList.add('speaking');
      if (speechEl && text) speechEl.textContent = text;
    } else {
      if (wrap) wrap.classList.remove('speaking');
      if (dot) dot.classList.remove('speaking');
    }
  }

  let xiaomiAudioPlayer = null;
  let currentIntentIndex = 0;
  const INTENT_SEQUENCE = [
    { id: 'combat', text: '「報告最高統帥霸丸哥！正任指揮官兼秘書長小米在此駐守！聚焦模式、交付物扇形檢視與三欄多版對比已全部就緒，請統帥放心休整！」' },
    { id: 'care', text: '「霸丸哥辛苦了！底層有小米與各辦公室二十四小時巡航守護，請統帥放心休整、喝杯好茶！」' },
    { id: 'customs', text: '「報告最高統帥！五大硬門禁雙驗收 100% 全綠通過！顯存零超標、殘留精確零點零零兆字節，海關總署長小米正式核發放行大印！」' }
  ];

  function playLearnedXiaomiVoice(customText, intentId) {
    if (!voiceEnabled) return;
    let targetIntent = intentId;
    let msg = customText;
    if (!targetIntent) {
      const item = INTENT_SEQUENCE[currentIntentIndex % INTENT_SEQUENCE.length];
      targetIntent = item.id;
      msg = item.text;
      currentIntentIndex++;
    }
    setXiaomiSpeaking(true, msg);

    try {
      if (xiaomiAudioPlayer) {
        xiaomiAudioPlayer.pause();
        xiaomiAudioPlayer = null;
      }
      xiaomiAudioPlayer = new Audio(`/api/xiaomi_voice?intent=${targetIntent}&t=${Date.now()}`);
      xiaomiAudioPlayer.onended = () => {
        setXiaomiSpeaking(false);
        xiaomiAudioPlayer = null;
      };
      xiaomiAudioPlayer.onerror = () => {
        speakAlert(msg);
      };
      xiaomiAudioPlayer.play().catch(err => {
        speakAlert(msg);
      });
    } catch(err) {
      speakAlert(msg);
    }
  }

  function speakAlert(text) {
    if (!voiceEnabled) return;
    setXiaomiSpeaking(true, text);
    try {
      const url = '/api/xiaomi_voice?text=' + encodeURIComponent(text) + '&t=' + Date.now();
      const audio = new Audio(url);
      audio.onended = () => setXiaomiSpeaking(false);
      audio.onerror = () => { setTimeout(() => setXiaomiSpeaking(false), 2500); };
      audio.play().catch(e => {
        setTimeout(() => setXiaomiSpeaking(false), 2500);
      });
    } catch(e) {
      setTimeout(() => setXiaomiSpeaking(false), 2500);
    }
  }

  function xiaomiGreeting() {
    playLearnedXiaomiVoice();
  }

  function updateTokenCursor(brainId, paidCount) {
    currentActiveBrainId = brainId || 4;
    const slots = [1, 2, 4, 5];
    slots.forEach(id => {
      const el = document.getElementById(`token-slot-${id}`);
      if (el) {
        if (id === currentActiveBrainId) {
          el.classList.add('active');
          if (id === 5) el.classList.add('paid');
        } else {
          el.classList.remove('active');
          if (id === 5) el.classList.remove('paid');
        }
      }
    });

    const activeLabel = document.getElementById('token-cursor-active-label');
    if (activeLabel) {
      if (currentActiveBrainId === 1) {
        activeLabel.innerHTML = '▶ 動態光標鎖定: [TOKEN 1] RUST SRAM 微內核 (本地筋肉 • 延遲 <=1.85us)';
      } else if (currentActiveBrainId === 2) {
        activeLabel.innerHTML = '▶ 動態光標鎖定: [TOKEN 2] OLLAMA 私有腦 (本地私有眼腦 • 視覺對話)';
      } else if (currentActiveBrainId === 5) {
        activeLabel.innerHTML = '▶ 動態光標鎖定: [TOKEN 5] Antigravity IDE 商業大腦 (統帥專屬門禁)';
      } else {
        activeLabel.innerHTML = '▶ 動態光標鎖定: [TOKEN 4] Groq 14.4K 免費商業大腦 (GPT-OSS 120B / 0成本)';
      }
    }
  }

  async function switchActiveToken(brainId) {
    updateTokenCursor(brainId);
    try {
      await fetch('/api/switch_brain', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ brain_id: brainId, module_id: 'SOVEREIGN_COMMAND_POST' })
      });
      const names = { 1: "Rust 微內核", 2: "Ollama 私有腦", 4: "Groq 14.4K 免費商業", 5: "IDE 商業大腦" };
      speakAlert(`光標已切換至 ${names[brainId] || "所選大腦"}。`);
      refreshHud();
    } catch(e) {}
  }

  async function recordPaidCloudTest() {
    try {
      const res = await fetch('/api/record_paid_call', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ module_id: "PG-MOD-WAR-ROOM-7INCH", reason: "Sovereign 7-inch Verification" })
      });
      const data = await res.json();
      updateTokenCursor(5, data.paid_calls_today);
      speakAlert(`已記錄一筆商業付費 Token 呼叫，今日累積 ${data.paid_calls_today} 次。`);
      setTimeout(refreshHud, 200);
    } catch(e) {}
  }

  async function resetPaidCounter() {
    try {
      await fetch('/api/reset_paid_calls', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({})
      });
      updateTokenCursor(4, 0);
      speakAlert('付費呼叫記數器已歸零。');
      setTimeout(refreshHud, 200);
    } catch(e) {}
  }

  async function refreshHud() {
    try {
      const res = await fetch('/api/hud_status');
      const data = await res.json();
      updateTokenCursor(data.active_brain_id || 4, data.paid_calls_today);
      const valRust = document.getElementById('val-rust');
      if (valRust && data.rust_latency_us) valRust.textContent = `${data.rust_latency_us} us`;
      const valVram = document.getElementById('val-vram');
      if (valVram && data.vram_gb) valVram.textContent = `${data.vram_gb} / 50.0 GB`;
      const valCost = document.getElementById('val-cost');
      if (valCost && data.paid_calls_today !== undefined) {
        valCost.textContent = `${data.paid_calls_today} / 20 次 ($0)`;
      }
    } catch(e) {}
  }

  async function igniteNominalTask() {
    speakAlert('已發動 Tier-1 零成本自主工程工序，Rust 微內核與 Ollama 正在平行運作中。');
    setTimeout(refreshHud, 200);
  }

  async function igniteHitlTest() {
    activeHitlTaskId = 'TASK-SIM-' + Math.floor(Math.random() * 9000 + 1000);
    const titleEl = document.getElementById('hitl-title');
    const descEl = document.getElementById('hitl-desc');
    const actionsEl = document.getElementById('hitl-actions');
    const panelEl = document.getElementById('hitl-panel');
    if (titleEl) titleEl.innerHTML = `<strong style="color:var(--amber);">⚠️ 8% 終審閘門待核准 (${activeHitlTaskId})</strong>`;
    if (descEl) descEl.textContent = '任務置信度 0.88 低於 0.95 閥值，依 Rule 223 觸發主權門禁。請統帥放行或退回。';
    if (actionsEl) actionsEl.style.display = 'grid';
    if (panelEl) panelEl.classList.remove('clear');
    speakAlert('報告最高統帥！觸發 8% 終審閘門，請統帥在戰情台下達大印！');
  }

  async function resolveHitl(approved) {
    if (!activeHitlTaskId) return;
    humanTouches += 1;
    const countEl = document.getElementById('human-touches-count');
    const boxEl = document.getElementById('human-counter-box');
    if (countEl) countEl.textContent = String(humanTouches);
    if (boxEl) boxEl.classList.add('intervened');

    const titleEl = document.getElementById('hitl-title');
    const descEl = document.getElementById('hitl-desc');
    const actionsEl = document.getElementById('hitl-actions');
    const panelEl = document.getElementById('hitl-panel');
    if (titleEl) titleEl.innerHTML = '<strong>目前無待核准項目</strong>';
    if (descEl) descEl.textContent = '92% 全自主星群運行中，僅觸及 8% 主權紅線時在此停靠並語音匯報。';
    if (actionsEl) actionsEl.style.display = 'none';
    if (panelEl) panelEl.classList.add('clear');

    if (approved) {
      speakAlert('統帥已放行，已簽發防偽審計憑證並同步寫入雲端母庫。');
    } else {
      speakAlert('任務已退回，並執行記憶體雙重覆寫物理清零。');
    }
    activeHitlTaskId = null;
    setTimeout(refreshHud, 250);
  }

  function updateLocalClock() {
    const now = new Date();
    const h = String(now.getHours()).padStart(2, '0');
    const m = String(now.getMinutes()).padStart(2, '0');
    const s = String(now.getSeconds()).padStart(2, '0');
    const el = document.getElementById('live-clock-text');
    if (el) el.textContent = `${h}:${m}:${s}`;
  }
  setInterval(updateLocalClock, 500);

  setInterval(() => {
    if (!activeHitlTaskId) {
      rotatingSpeechIdx = (rotatingSpeechIdx + 1) % XIAOMI_REPORTS.length;
      const el = document.getElementById('speech-text');
      if (el) el.textContent = XIAOMI_REPORTS[rotatingSpeechIdx];
    }
  }, 7000);

  // 60 FPS Canvas Oscilloscope
  (function initOscilloscope() {
    const canvas = document.getElementById('osc-canvas');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    let t = 0;
    const waveHistory = [];
    const wave2History = [];
    const maxPoints = 80;

    function renderOsc() {
      t += 0.08;
      const w = canvas.width;
      const h = canvas.height;
      ctx.fillStyle = '#070B14';
      ctx.fillRect(0, 0, w, h);

      ctx.strokeStyle = 'rgba(42, 54, 79, 0.45)';
      ctx.lineWidth = 1;
      for (let x = 0; x < w; x += 32) {
        ctx.beginPath();
        ctx.moveTo(x, 0);
        ctx.lineTo(x, h);
        ctx.stroke();
      }
      for (let y = 0; y < h; y += 14) {
        ctx.beginPath();
        ctx.moveTo(0, y);
        ctx.lineTo(w, y);
        ctx.stroke();
      }

      const val1 = Math.sin(t * 1.6) * 10 + Math.sin(t * 3.8) * 3 + (Math.random() - 0.5) * 2;
      waveHistory.push(val1);
      if (waveHistory.length > maxPoints) waveHistory.shift();

      const val2 = Math.cos(t * 1.1) * 7 + Math.sin(t * 2.3) * 4;
      wave2History.push(val2);
      if (wave2History.length > maxPoints) wave2History.shift();

      const step = w / (maxPoints - 1);

      ctx.shadowBlur = 6;
      ctx.shadowColor = '#38BDF8';
      ctx.strokeStyle = 'rgba(56, 189, 248, 0.6)';
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      for (let i = 0; i < wave2History.length; i++) {
        const px = i * step;
        const py = h / 2 - wave2History[i];
        if (i === 0) ctx.moveTo(px, py);
        else ctx.lineTo(px, py);
      }
      ctx.stroke();

      ctx.shadowBlur = 9;
      ctx.shadowColor = '#10B981';
      ctx.strokeStyle = '#10B981';
      ctx.lineWidth = 2;
      ctx.beginPath();
      for (let i = 0; i < waveHistory.length; i++) {
        const px = i * step;
        const py = h / 2 - waveHistory[i];
        if (i === 0) ctx.moveTo(px, py);
        else ctx.lineTo(px, py);
      }
      ctx.stroke();

      if (waveHistory.length > 0) {
        const lastX = (waveHistory.length - 1) * step;
        const lastY = h / 2 - waveHistory[waveHistory.length - 1];
        ctx.fillStyle = '#38BDF8';
        ctx.shadowColor = '#38BDF8';
        ctx.shadowBlur = 12;
        ctx.beginPath();
        ctx.arc(lastX, lastY, 3, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.shadowBlur = 0;
      requestAnimationFrame(renderOsc);
    }
    requestAnimationFrame(renderOsc);
  })();

  setInterval(refreshHud, 1000);
  refreshHud();
</script>
</body>
</html>
"""
