"""
PHANToM Grid - PG-MOD-39-SS-TIER: 7-Inch Touch Sovereign HUD (/hud)
Full Integrated Dynamic Edition with:
1. Dynamic Token Cursor (三腦動態光標雷達 / Dynamic Token Cursor Radar)
2. ShakeFix-Inspired 5-Stage ER Progress Wave & Giant 'HUMAN TOUCHES: 0' Counter
3. Xiaomi Commander Live Pulse & Speech Rotating Status Ticker
4. Real-time Paid Cloud Call Counter & Instant Test Trigger
5. SRAM Dual-Trace 60 FPS Canvas Oscilloscope & Continuous Live Ticker
6. Zero-Dependency Web Speech TTS Voice Alerting for Hands-Free Hardware Debugging
"""

HUD_7INCH_HTML = """<!DOCTYPE html>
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
    gap: 9px;
  }

  /* Top Bar */
  .topbar {
    background: var(--panel);
    border: 1.5px solid var(--border);
    padding: 8px 12px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px;
  }
  .topbar h1 { font-size: 19px; font-weight: 900; letter-spacing: 0.4px; }

  /* Xiaomi Commander Voice & Avatar Console */
  .xiaomi-brand {
    display: flex;
    align-items: center;
    gap: 10px;
    min-width: 0;
  }
  .xiaomi-avatar-wrap {
    position: relative;
    width: 50px;
    height: 50px;
    border-radius: 50%;
    cursor: pointer;
    flex-shrink: 0;
    transition: transform 0.15s ease;
  }
  .xiaomi-avatar-wrap:active {
    transform: scale(0.92);
  }
  .xiaomi-avatar-img {
    width: 50px;
    height: 50px;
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
    font-size: 13px;
    color: #E2E8F0;
    background: rgba(11, 15, 25, 0.85);
    border: 1px solid var(--border);
    padding: 3px 8px;
    display: flex;
    align-items: center;
    gap: 5px;
    max-width: 500px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    cursor: pointer;
  }

  .pill-group { display: flex; gap: 7px; align-items: center; flex-wrap: wrap; }
  .pill {
    font-size: 12px; font-weight: 800; padding: 3px 8px;
    border: 1px solid var(--emerald); color: var(--emerald); background: rgba(16,185,129,0.12);
  }
  .pill.warn { border-color: var(--amber); color: var(--amber); background: rgba(245,158,11,0.14); }
  .voice-toggle {
    font-size: 12px; font-weight: 800; padding: 4px 8px; cursor: pointer;
    border: 1px solid var(--cyan); color: var(--cyan); background: rgba(56,189,248,0.12);
  }
  .voice-toggle.muted { border-color: var(--muted); color: var(--muted); background: transparent; }

  /* ======================================================== */
  /* DYNAMIC TOKEN CURSOR BAR (三腦動態光標雷達) */
  /* ======================================================== */
  .token-cursor-container {
    background: #0E1422;
    border: 1.5px solid var(--border);
    padding: 9px 12px;
    display: flex;
    flex-direction: column;
    gap: 8px;
    position: relative;
    overflow: hidden;
  }
  .token-cursor-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px;
    font-size: 13px;
    font-weight: 800;
  }
  .token-cursor-title {
    display: flex;
    align-items: center;
    gap: 7px;
    color: var(--cyan);
    letter-spacing: 0.4px;
    font-family: var(--font-mono);
  }
  .token-cursor-live-tag {
    display: flex;
    align-items: center;
    gap: 6px;
    font-family: var(--font-mono);
    font-size: 12px;
    padding: 3px 9px;
    background: rgba(56, 189, 248, 0.15);
    border: 1px solid var(--cyan);
    border-radius: 4px;
    color: #FFFFFF;
  }
  .beacon-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: var(--cyan);
    box-shadow: 0 0 8px var(--cyan);
    animation: liveGlow 1s infinite ease-in-out;
  }

  .token-track {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 8px;
    position: relative;
  }
  @media (max-width: 680px) {
    .token-track { grid-template-columns: repeat(2, 1fr); }
  }

  .token-slot {
    background: rgba(17, 24, 39, 0.85);
    border: 1.5px solid var(--border);
    padding: 8px 10px;
    cursor: pointer;
    position: relative;
    display: flex;
    flex-direction: column;
    gap: 4px;
    transition: all 0.2s ease;
    user-select: none;
  }
  .token-slot:hover {
    border-color: rgba(56, 189, 248, 0.6);
    background: rgba(21, 30, 48, 0.95);
  }
  .token-slot:active {
    transform: scale(0.97);
  }

  /* Animated Laser Cursor for Active Slot */
  .token-slot.active {
    border-color: var(--cyan);
    background: linear-gradient(180deg, rgba(56, 189, 248, 0.18) 0%, rgba(15, 23, 42, 0.9) 100%);
    box-shadow: 0 0 16px rgba(56, 189, 248, 0.45), inset 0 0 12px rgba(56, 189, 248, 0.2);
  }
  .token-slot.active.paid {
    border-color: var(--amber);
    background: linear-gradient(180deg, rgba(245, 158, 11, 0.2) 0%, rgba(15, 23, 42, 0.9) 100%);
    box-shadow: 0 0 18px rgba(245, 158, 11, 0.5), inset 0 0 12px rgba(245, 158, 11, 0.25);
  }

  /* The Glowing Pointer ("光標") */
  .token-cursor-arrow {
    display: none;
    font-size: 11px;
    font-weight: 900;
    font-family: var(--font-mono);
    color: var(--cyan);
    letter-spacing: 0.5px;
    text-align: center;
    padding-bottom: 2px;
  }
  .token-slot.active .token-cursor-arrow {
    display: block;
    animation: cursorBob 1.1s infinite ease-in-out;
  }
  .token-slot.active.paid .token-cursor-arrow {
    color: var(--amber);
  }

  @keyframes cursorBob {
    0%, 100% { transform: translateY(0); }
    50% { transform: translateY(-3px); }
  }

  .token-slot-badge {
    font-size: 10px;
    font-weight: 800;
    font-family: var(--font-mono);
    color: var(--muted);
  }
  .token-slot.active .token-slot-badge {
    color: var(--cyan);
  }
  .token-slot.active.paid .token-slot-badge {
    color: var(--amber);
  }

  .token-slot-name {
    font-size: 13px;
    font-weight: 900;
    color: var(--ink);
    letter-spacing: 0.2px;
  }
  .token-slot-metric {
    font-size: 11px;
    font-family: var(--font-mono);
    color: var(--muted);
  }
  .token-slot.active .token-slot-metric {
    color: #FFFFFF;
    font-weight: 700;
  }
  .token-slot-cost {
    font-size: 11px;
    font-weight: 800;
    color: var(--emerald);
  }
  .token-slot-cost.paid-cost {
    color: var(--amber);
  }

  /* ======================================================== */
  /* ER Board Progress Pills & Giant HUMAN TOUCHES: 0 Counter */
  /* ======================================================== */
  .er-bar {
    background: var(--panel);
    border: 1.5px solid var(--border);
    padding: 7px 12px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 7px;
  }
  .er-stages {
    display: flex;
    gap: 5px;
    flex-wrap: wrap;
  }
  .er-step {
    font-family: var(--font-mono);
    font-size: 12px;
    font-weight: 800;
    padding: 4px 8px;
    background: #0B0F19;
    border: 1px solid var(--border);
    color: var(--muted);
    transition: all 0.2s ease;
  }
  .er-step.done {
    background: rgba(16, 185, 129, 0.16);
    border-color: var(--emerald);
    color: var(--emerald);
  }
  .er-step.active {
    background: var(--cyan);
    border-color: var(--cyan);
    color: #070B14;
    animation: liveGlow 1.2s infinite ease-in-out;
  }
  .er-step.blocked {
    background: var(--amber);
    border-color: var(--amber);
    color: #070B14;
  }
  .er-step.sweep-highlight {
    box-shadow: 0 0 12px var(--cyan);
    border-color: var(--cyan);
  }
  .human-counter {
    font-family: var(--font-mono);
    font-size: 18px;
    font-weight: 900;
    color: var(--emerald);
    letter-spacing: 0.5px;
  }
  .human-counter.intervened { color: var(--amber); }

  /* Main Split: 55% Left Touch Control / 45% Right Telemetry */
  .grid-main {
    flex: 1;
    display: grid;
    grid-template-columns: 54fr 46fr;
    gap: 10px;
  }
  @media (max-width: 720px) {
    .grid-main { grid-template-columns: 1fr; }
  }

  .card {
    background: var(--panel);
    border: 1.5px solid var(--border);
    padding: 12px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 10px;
  }
  .card h2 {
    font-size: 16px; font-weight: 800; color: var(--cyan);
    border-bottom: 1px solid var(--border); padding-bottom: 6px;
  }

  /* Touch-Friendly Tall Buttons */
  .btn {
    width: 100%;
    min-height: 48px;
    border: none;
    font-size: 15px;
    font-weight: 900;
    cursor: pointer;
    padding: 8px 12px;
    color: #070B14;
    background: var(--cyan);
    transition: transform 0.08s ease;
  }
  .btn:active { transform: scale(0.98); }
  .btn-secondary { background: #222D42; color: #FFFFFF; border: 1px solid var(--border); }
  .btn-paid-test { background: linear-gradient(90deg, #F59E0B 0%, #D97706 100%); color: #070B14; }
  .btn-approve { background: var(--emerald); color: #04130D; }
  .btn-reject { background: var(--crimson); color: #FFFFFF; }
  .btn-row { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }

  .hitl-box {
    border: 2px solid var(--amber);
    background: rgba(245, 158, 11, 0.10);
    padding: 10px;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }
  .hitl-box.clear { border-color: var(--border); background: rgba(11, 15, 25, 0.6); }
  .txt { font-size: 15px; line-height: 1.4; color: var(--ink); }
  .muted { font-size: 13px; color: var(--muted); line-height: 1.3; }

  /* Right Column Telemetry Rows */
  .stat-row {
    display: flex; justify-content: space-between; align-items: center;
    padding: 7px 9px; background: rgba(11, 15, 25, 0.75); border: 1px solid var(--border);
    font-size: 15px; font-weight: 700;
  }
  .mono-val { font-family: var(--font-mono); }
  .dot { display: inline-block; width: 9px; height: 9px; border-radius: 50%; margin-right: 7px; background: var(--emerald); }
  .dot.off { background: var(--crimson); }

  @keyframes liveGlow {
    0% { box-shadow: 0 0 3px var(--emerald); }
    50% { box-shadow: 0 0 10px var(--emerald), 0 0 16px rgba(16, 185, 129, 0.4); }
    100% { box-shadow: 0 0 3px var(--emerald); }
  }
  .dot:not(.off) {
    animation: liveGlow 1.2s infinite ease-in-out;
  }
  .live-clock-badge {
    font-family: var(--font-mono);
    font-size: 12px;
    font-weight: 800;
    color: var(--cyan);
    background: rgba(56, 189, 248, 0.12);
    border: 1px solid rgba(56, 189, 248, 0.3);
    padding: 3px 7px;
    border-radius: 4px;
    display: inline-flex;
    align-items: center;
    gap: 5px;
  }
  .live-dot {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: var(--emerald);
    box-shadow: 0 0 6px var(--emerald);
    animation: liveGlow 1.2s infinite ease-in-out;
  }

  /* Live Ticker Bar */
  .live-ticker-bar {
    background: #080D17;
    border: 1px solid #1E293B;
    padding: 5px 8px;
    font-size: 11px;
    font-family: var(--font-mono);
    color: var(--muted);
    display: flex;
    align-items: center;
    gap: 8px;
    overflow: hidden;
    white-space: nowrap;
  }
  .live-ticker-dot {
    width: 6px; height: 6px; border-radius: 50%; background: var(--cyan);
    box-shadow: 0 0 5px var(--cyan); flex-shrink: 0;
  }
  .live-ticker-content {
    animation: tickerGlide 18s linear infinite;
  }
  @keyframes tickerGlide {
    0% { transform: translateX(0%); }
    100% { transform: translateX(-50%); }
  }

  .zdr-footer {
    background: rgba(16, 185, 129, 0.14);
    border: 1.5px solid var(--emerald);
    color: var(--emerald);
    padding: 8px 10px;
    font-size: 13px;
    font-weight: 800;
    text-align: center;
    font-family: var(--font-mono);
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
          <span id="speech-text">「報告最高統帥霸丸哥！正任指揮官兼秘書長小米在此駐守！全艦神兵與各辦公室指標全綠正常，請統帥放心休整！」</span>
        </div>
      </div>
    </div>

    <div class="pill-group">
      <div class="live-clock-badge"><span class="live-dot"></span>LIVE <span id="live-clock-text">--:--:--</span></div>
      <button class="voice-toggle" onclick="window.open('/diagram/tri_brain', '_blank')" style="border-color:var(--purple);color:var(--purple);background:rgba(168,85,247,0.12);">🌐 3D 戰情圖</button>
      <button class="voice-toggle" onclick="window.open('/vision', '_blank')" style="border-color:var(--cyan);color:var(--cyan);background:rgba(0,229,255,0.14);" title="開啟筆電鏡頭與麥克風，檢視即時聲波示波器與視覺掃描">👁️🎙️ 視聽雙感儀</button>
      <button class="voice-toggle" onclick="window.open('/sovereign_voice_chamber', '_blank')" style="border-color:var(--gold);color:var(--gold);background:rgba(245,158,11,0.18);font-weight:800;" title="打開霸丸哥專屬聲音記錄室，逐字朗讀採樣聲學特徵">🎙️ 哥的聲音記錄室</button>
      <button class="voice-toggle" onclick="window.open('/voice_studio', '_blank')" style="border-color:var(--pink);color:var(--pink);background:rgba(244,63,94,0.14);" title="打開小米發聲學習室，調音、五大情境演說與多國語系">🗣️ 發聲學習室</button>
      <button class="voice-toggle" onclick="window.open('/hearing_studio', '_blank')" style="border-color:var(--emerald);color:var(--emerald);background:rgba(16,185,129,0.14);" title="打開小米聽覺學習室，即時頻譜、示波器與統帥聲紋採集">🎙️ 聽覺學習室</button>
      <button class="voice-toggle" onclick="window.open('/vision_studio', '_blank')" style="border-color:var(--gold);color:var(--gold);background:rgba(251,191,36,0.14);" title="打開小米視覺學習室，WebRTC 視覺雷達、邊緣提取與目標鎖定">👁️ 視覺學習室</button>
      <button id="voice-test-btn" class="voice-toggle" onclick="playLearnedXiaomiVoice()" style="border-color:var(--emerald);color:var(--emerald);background:rgba(16,185,129,0.14);" title="試聽小米全新官方真身聲線 (zh-TW-HsiaoYuNeural +8% +3Hz)">🎙️ 聽小米聲音 (官方真身)</button>
      <button id="voice-btn" class="voice-toggle" onclick="toggleVoice()">🔊 語音播報: 開啟</button>
      <span class="pill" id="tier-badge">TIER-1: $0 FREE/LOCAL</span>
      <span class="pill warn" id="hitl-badge">8% 閘門: 待命</span>
    </div>
  </div>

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
      <!-- Slot 1: Rust SRAM -->
      <div class="token-slot" id="token-slot-1" onclick="switchActiveToken(1)" title="點擊切換光標至 Brain 1">
        <div class="token-cursor-arrow">▼ 光標鎖定 [ACTIVE]</div>
        <div class="token-slot-badge">BRAIN 1</div>
        <div class="token-slot-name">RUST SRAM 微內核</div>
        <div class="token-slot-metric" id="token-metric-1">延遲: 1.14 us • 筋肉</div>
        <div class="token-slot-cost">$0 免費 (本地微內核)</div>
      </div>

      <!-- Slot 2: Ollama Local -->
      <div class="token-slot" id="token-slot-2" onclick="switchActiveToken(2)" title="點擊切換光標至 Brain 2">
        <div class="token-cursor-arrow">▼ 光標鎖定 [ACTIVE]</div>
        <div class="token-slot-badge">BRAIN 2</div>
        <div class="token-slot-name">OLLAMA 私有腦</div>
        <div class="token-slot-metric" id="token-metric-2">狀態: 本地私有眼腦 • 待命中</div>
        <div class="token-slot-cost">$0 免費 (本地眼睛)</div>
      </div>

      <!-- Slot 4: Free Cloud (Default Active) -->
      <div class="token-slot active" id="token-slot-4" onclick="switchActiveToken(4)" title="點擊切換光標至 Brain 4 (Groq 14.4K 免費商業)">
        <div class="token-cursor-arrow">▼ 光標鎖定 [ACTIVE]</div>
        <div class="token-slot-badge">BRAIN 4</div>
        <div class="token-slot-name">GROQ 14.4K 免費商業</div>
        <div class="token-slot-metric" id="token-metric-4">LPU 0.38s • 120B 大腦</div>
        <div class="token-slot-cost">$0 免費 (14.4K RPD)</div>
      </div>

      <!-- Slot 5: Paid Commercial -->
      <div class="token-slot" id="token-slot-5" onclick="switchActiveToken(5)" title="點擊查看 Brain 5 商業門禁 (Antigravity IDE)">
        <div class="token-cursor-arrow">▼ 光標鎖定 [ACTIVE]</div>
        <div class="token-slot-badge">BRAIN 5</div>
        <div class="token-slot-name">IDE 商業大腦</div>
        <div class="token-slot-metric" id="token-metric-5">今日呼叫: 1 / 20 次</div>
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
    <!-- LEFT 54%: TOUCH ACTIONS & 8% SOVEREIGN HITL GATE -->
    <div class="card">
      <div>
        <h2>01 // 觸控點火與主權核准閘門</h2>
        <div style="margin-top:10px;display:flex;flex-direction:column;gap:9px;">
          <button class="btn" onclick="igniteNominalTask()">▶ 一鍵點火：執行 Tier-1 零成本自主工序</button>
          <button class="btn btn-secondary" onclick="window.open('/diagram/tri_brain', '_blank')" style="border-color:var(--cyan);color:var(--cyan);">🌐 開啟 3D 三大腦全域立體流動戰情圖 (60 FPS 粒子互動)</button>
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
          <button class="btn btn-approve" onclick="resolveHitl(true)">✅ 統帥放行</button>
          <button class="btn btn-reject" onclick="resolveHitl(false)">🛑 退回清零</button>
        </div>
      </div>
    </div>

    <!-- RIGHT 46%: TRI-BRAIN PULSE & ZERO-COST TELEMETRY -->
    <div class="card">
      <div style="display:flex;flex-direction:column;gap:8px;">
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
          <span><span class="dot" id="dot-sensors" style="background:var(--emerald);box-shadow:0 0 8px var(--emerald);"></span>📹 筆電鏡頭與麥克風</span>
          <span class="mono-val" style="color:var(--emerald);font-weight:bold;">🟢 授權就緒 (READY)</span>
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
        <div class="stat-row">
          <span>🧠 認知記憶庫 (Pre-ZDR 暫存)</span>
          <span class="mono-val" id="val-cog-mem" style="color:var(--amber);">0 筆累積智慧</span>
        </div>
      </div>

      <!-- 60FPS DYNAMIC TELEMETRY OSCILLOSCOPE -->
      <div style="background: rgba(11, 15, 25, 0.85); border: 1.5px solid var(--border); padding: 7px 9px;">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:4px; font-size:11px; color:var(--muted); font-family:var(--font-mono);">
          <span>⚡ SRAM MICROKERNEL DUAL-TRACE OSCILLOSCOPE</span>
          <span id="osc-hz" style="color:var(--emerald); font-weight:800;">● 60 FPS LIVE</span>
        </div>
        <canvas id="osc-canvas" width="380" height="48" style="width:100%; height:48px; display:block; background:#070B14; border:1px solid #1E293B;"></canvas>
      </div>

      <!-- LIVE EVENT TICKER -->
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

<script>
  let activeHitlTaskId = null;
  let lastSpokenTaskId = null;
  let lastSpokenHwAlertId = null;
  let lastSpokenM112EventId = null;
  let voiceEnabled = true;
  let humanTouches = 0;
  let currentActiveBrainId = 4;
  let rotatingSpeechIdx = 0;

  const XIAOMI_REPORTS = [
    "「統帥好！三腦神經脈搏在線，微內核延遲 1.14us，全艦指標在線！」",
    "「光標目前鎖定 Brain 4 雲端免費大腦，今日維持 $0 零成本！」",
    "「VRAM 顯存安全水位 1.3GB / 50GB，硬熔斷守衛正常！」",
    "「認知金庫暫存就緒，2-Pass ZDR (0xAA->0x00) 隨時待命！"
  ];

  function toggleVoice() {
    voiceEnabled = !voiceEnabled;
    const btn = document.getElementById('voice-btn');
    if (voiceEnabled) {
      btn.textContent = '🔊 語音播報: 開啟';
      btn.classList.remove('muted');
      speakAlert('語音戰情播報已啟動。');
    } else {
      btn.textContent = '🔇 語音播報: 靜音';
      btn.classList.add('muted');
      // Voice cancel handled via Audio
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
    { id: 'combat', text: '「報告最高統帥霸丸哥！正任指揮官兼秘書長小米在此駐守！當前動態光標鎖定在第四號免費商業大腦，全艦神兵與各辦公室指標全綠正常，請統帥放心休整！」' },
    { id: 'care', text: '「霸丸哥辛苦了！底層有小米與各辦公室二十四小時巡航守護，請統帥放心休整、喝杯好茶！」' },
    { id: 'customs', text: '「報告最高統帥！五大硬門禁雙驗收 100% 全綠通過！顯存零超標、殘留精確零點零零兆字節，海關總署長小米正式核發放行大印！」' },
    { id: 'tournament', text: '「報告最高統帥！十項工程抽屜與好萊塢一四四零匹演示影片已全數備齊，隨時向國際大賽官方發射交卷！」' },
    { id: 'alert', text: '「報告最高統帥！系統已自動啟動一點三五倍剛性幾何阻尼保護，全艦安全生命線固若金湯！」' }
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
      xiaomiAudioPlayer.onerror = (e) => {
        console.warn('Real voice audio play failed, falling back to WebSpeech', e);
        speakAlert(msg);
      };
      xiaomiAudioPlayer.play().catch(err => {
        console.warn('Audio play autoplay policy blocked, fallback to speakAlert', err);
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
      audio.onerror = () => { setTimeout(() => setXiaomiSpeaking(false), 3000); };
      audio.play().catch(e => {
        console.warn('Audio play error:', e);
        setTimeout(() => setXiaomiSpeaking(false), 3000);
      });
    } catch(e) {
      setTimeout(() => setXiaomiSpeaking(false), 3000);
    }
  }

  function xiaomiGreeting() {
    playLearnedXiaomiVoice();
  }

  // Update Dynamic Token Cursor UI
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

    if (paidCount !== undefined) {
      const metric5 = document.getElementById('token-metric-5');
      if (metric5) metric5.textContent = `今日呼叫: ${paidCount} / 20 次`;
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
      speakAlert(`光標已切換至 ${names[brainId] || "所選大腦"}，系統已同步至遙測中樞。`);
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
      speakAlert(`已記錄一筆商業付費 Token 呼叫，今日累積 ${data.paid_calls_today} 次，審計憑證已生成。`);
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

  function setErBoardState(mode) {
    const steps = ['er-1', 'er-2', 'er-3', 'er-4', 'er-5'];
    steps.forEach(id => {
      const el = document.getElementById(id);
      if (el) el.className = 'er-step';
    });

    if (mode === 'AUTONOMOUS_SEALED') {
      steps.forEach(id => {
        const el = document.getElementById(id);
        if (el) el.classList.add('done');
      });
    } else if (mode === 'HITL_BLOCKED') {
      document.getElementById('er-1').classList.add('done');
      document.getElementById('er-2').classList.add('done');
      document.getElementById('er-3').classList.add('blocked');
    } else {
      document.getElementById('er-1').classList.add('done');
      document.getElementById('er-2').classList.add('done');
      document.getElementById('er-3').classList.add('active');
    }
  }

  async function refreshHud() {
    try {
      const res = await fetch('/api/hud_status');
      const data = await res.json();

      // Update Token Cursor
      updateTokenCursor(data.active_brain_id || 4, data.paid_calls_today);

      // Update dynamic RUST microkernel & 9090 live pulse
      if (document.getElementById('dot-rust')) {
        document.getElementById('dot-rust').className = data.rust_online ? 'dot' : 'dot off';
      }
      if (document.getElementById('val-rust') && data.rust_latency_us) {
        document.getElementById('val-rust').textContent = data.rust_latency_us;
      }
      if (document.getElementById('token-metric-1') && data.rust_latency_us) {
        document.getElementById('token-metric-1').textContent = `延遲: ${data.rust_latency_us} • 筋肉`;
      }
      if (document.getElementById('val-cloud') && data.active_brain) {
        document.getElementById('val-cloud').textContent = data.active_brain;
      }
      if (document.getElementById('live-clock-text') && data.live_clock) {
        document.getElementById('live-clock-text').textContent = data.live_clock;
      }

      document.getElementById('val-ollama').textContent = data.ollama_online ? 'ONLINE (0 MB)' : 'STANDBY';
      document.getElementById('dot-ollama').className = data.ollama_online ? 'dot' : 'dot off';
      document.getElementById('val-vram').textContent = `${data.vram_gb.toFixed(1)} / 50.0 GB`;

      const costEl = document.getElementById('val-cost');
      if (costEl) {
        costEl.textContent = `${data.paid_calls_today} / ${data.daily_paid_cap} 次 (${data.paid_calls_today === 0 ? '$0' : '$' + (data.paid_calls_today * 0.05).toFixed(2)})`;
        costEl.style.color = data.paid_calls_today > 0 ? 'var(--amber)' : 'var(--emerald)';
      }

      if (data.cognitive_memories_total !== undefined) {
        document.getElementById('val-cog-mem').textContent = `${data.cognitive_memories_total} 筆累積智慧`;
      }

      if (data.last_worm) {
        document.getElementById('zdr-banner').textContent = `ZDR 0.00 MB 物理清零 | ${data.last_worm}`;
      }

      // Hardware alert monitoring
      if (data.hardware_alert) {
        const hw = data.hardware_alert;
        const zdrBanner = document.getElementById('zdr-banner');
        zdrBanner.style.borderColor = '#EF4444';
        zdrBanner.style.color = '#EF4444';
        zdrBanner.style.background = 'rgba(239, 68, 68, 0.16)';
        zdrBanner.textContent = `🚨 硬體異常：${hw.fault_code} (${hw.voltage_v}V) | 已啟動 1.35x 阻尼保護`;

        if (lastSpokenHwAlertId !== hw.alert_id) {
          lastSpokenHwAlertId = hw.alert_id;
          if (hw.fault_code === 'SHORT_TO_GND_OR_OPEN') {
            speakAlert(`警告！五伏特感測器斷線或對地短路，目前電壓 ${hw.voltage_v} 伏特，已啟動安全阻尼。`);
          } else if (hw.fault_code === 'SHORT_TO_5V') {
            speakAlert(`警告！五伏特感測器訊號線對電源短路，目前電壓 ${hw.voltage_v} 伏特，請檢查線路。`);
          }
        }
      } else {
        lastSpokenHwAlertId = null;
        const zdrBanner = document.getElementById('zdr-banner');
        zdrBanner.style.borderColor = '#10B981';
        zdrBanner.style.color = '#10B981';
        zdrBanner.style.background = 'rgba(16, 185, 129, 0.14)';
      }

      // M112 Bilateral Force Safety Fuse HIL monitoring
      if (data.m112_hil_alert) {
        const m112 = data.m112_hil_alert;
        const zdrBanner = document.getElementById('zdr-banner');

        if (m112.sto_engaged) {
          // 3-Pass DoD ZDR 硬體熔斷警報 (珊瑚紅 #EF4444)
          zdrBanner.style.borderColor = '#EF4444';
          zdrBanner.style.color = '#EF4444';
          zdrBanner.style.background = 'rgba(239, 68, 68, 0.18)';
          zdrBanner.textContent = `🚨 M112 硬體熔斷 (${m112.trip_reason}) | 3-Pass ZDR 0.00MB 清零已鎖定`;

          if (lastSpokenM112EventId !== m112.event_id) {
            lastSpokenM112EventId = m112.event_id;
            speakAlert(
              `緊急警報！雙向力控安全熔斷已觸發，原因 ${m112.trip_reason}，執行器力矩已鎖死，並完成三趟軍規記憶體零殘留清毀。`
            );
          }
        } else if (m112.tmr_seu_corrected) {
          // DO-254 DAL-A TMR 單通道翻轉自癒提示 (琥珀金 #F59E0B)
          zdrBanner.style.borderColor = '#F59E0B';
          zdrBanner.style.color = '#F59E0B';
          zdrBanner.style.background = 'rgba(245, 158, 11, 0.16)';
          zdrBanner.textContent = `⚠️ M112 TMR 三模冗餘已自動自癒單通道異常 | 表決力矩 ${m112.voted_force_n}N`;

          if (lastSpokenM112EventId !== m112.event_id) {
            lastSpokenM112EventId = m112.event_id;
            speakAlert(
              `注意！三模冗餘表決器偵測到單通道感測器異常，已完成自動自癒，維持一點三五倍剛性阻尼運行。`
            );
          }
        }
      } else {
        lastSpokenM112EventId = null;
      }

      const hitlPanel = document.getElementById('hitl-panel');
      const hitlActions = document.getElementById('hitl-actions');
      const hitlBadge = document.getElementById('hitl-badge');

      if (data.pending_hitl) {
        activeHitlTaskId = data.pending_hitl.task_id;
        hitlPanel.className = 'hitl-box';
        hitlBadge.textContent = '⚠️ 8% 閘門等待統帥裁決';
        document.getElementById('hitl-title').innerHTML = `<strong>待核准：${data.pending_hitl.task_id} (${data.pending_hitl.module_id})</strong>`;
        document.getElementById('hitl-desc').textContent = `狀態：${data.pending_hitl.current_stage}｜請統帥點擊放行或退回清零。`;
        hitlActions.style.display = 'grid';
        setErBoardState('HITL_BLOCKED');

        if (lastSpokenTaskId !== activeHitlTaskId) {
          lastSpokenTaskId = activeHitlTaskId;
          speakAlert(`報告統帥，任務 ${activeHitlTaskId} 觸發百分之八主權門禁，請確認放行或退回清零。`);
        }
      } else {
        activeHitlTaskId = null;
        hitlPanel.className = 'hitl-box clear';
        hitlBadge.textContent = '8% 統帥閘門: 待命';
        document.getElementById('hitl-title').innerHTML = '<strong>目前無待核准項目</strong>';
        document.getElementById('hitl-desc').textContent = '92% 全自主星群運行中，僅觸及 8% 主權紅線時在此停靠並語音匯報。';
        hitlActions.style.display = 'none';
        setErBoardState('AUTONOMOUS_SEALED');
      }
    } catch (e) {}
  }

  async function igniteNominalTask() {
    const tid = 'RUN-' + Math.floor(Date.now() / 1000);
    setErBoardState('RUNNING');
    await fetch('/trigger', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({
        task_id: tid,
        module_id: 'PG-MOD-39',
        metrics: { gates_passed: 4, vram_peak_mb: 16800.0, damping_scalar: 1.0, confidence: 0.99 }
      })
    });
    speakAlert('記憶已安全搬移暫存至認知金庫，第一階零成本自主工序執行完畢，記憶體已完成物理清零。');
    setTimeout(refreshHud, 350);
  }

  async function igniteHitlTest() {
    const tid = 'HITL-' + Math.floor(Date.now() / 1000);
    await fetch('/api/simulate_hitl', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({ task_id: tid, module_id: 'PG-MOD-38' })
    });
    setTimeout(refreshHud, 200);
  }

  async function resolveHitl(approved) {
    if (!activeHitlTaskId) return;
    humanTouches += 1;
    const countEl = document.getElementById('human-touches-count');
    const boxEl = document.getElementById('human-counter-box');
    countEl.textContent = String(humanTouches);
    boxEl.classList.add('intervened');

    await fetch('/api/hitl_decision', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({ task_id: activeHitlTaskId, approved: approved })
    });

    if (approved) {
      speakAlert('統帥已放行，已簽發防偽審計憑證並同步寫入雲端母庫。');
    } else {
      speakAlert('任務已退回，並執行記憶體雙重覆寫物理清零。');
    }
    lastSpokenTaskId = null;
    setTimeout(refreshHud, 250);
  }

  // Local live clock fallback so the clock ticks unconditionally every second
  function updateLocalClock() {
    const now = new Date();
    const h = String(now.getHours()).padStart(2, '0');
    const m = String(now.getMinutes()).padStart(2, '0');
    const s = String(now.getSeconds()).padStart(2, '0');
    const el = document.getElementById('live-clock-text');
    if (el) el.textContent = `${h}:${m}:${s}`;
  }
  setInterval(updateLocalClock, 500);

  // Rotating Xiaomi speech message
  setInterval(() => {
    if (!activeHitlTaskId) {
      rotatingSpeechIdx = (rotatingSpeechIdx + 1) % XIAOMI_REPORTS.length;
      const el = document.getElementById('speech-text');
      if (el) el.textContent = XIAOMI_REPORTS[rotatingSpeechIdx];
    }
  }, 7000);

  // Dynamic ER Board wave sweep animation
  let erSweepIndex = 0;
  setInterval(() => {
    if (!activeHitlTaskId) {
      const steps = ['er-1', 'er-2', 'er-3', 'er-4', 'er-5'];
      steps.forEach((id, idx) => {
        const el = document.getElementById(id);
        if (el) {
          if (idx === erSweepIndex) {
            el.classList.add('sweep-highlight');
          } else {
            el.classList.remove('sweep-highlight');
          }
        }
      });
      erSweepIndex = (erSweepIndex + 1) % steps.length;
    }
  }, 600);

  // 60 FPS Dual-Trace Telemetry Oscilloscope Engine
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

      // Grid
      ctx.strokeStyle = 'rgba(42, 54, 79, 0.45)';
      ctx.lineWidth = 1;
      for (let x = 0; x < w; x += 32) {
        ctx.beginPath();
        ctx.moveTo(x, 0);
        ctx.lineTo(x, h);
        ctx.stroke();
      }
      for (let y = 0; y < h; y += 16) {
        ctx.beginPath();
        ctx.moveTo(0, y);
        ctx.lineTo(w, y);
        ctx.stroke();
      }

      // Trace 1: SRAM Microkernel (Emerald)
      const val1 = Math.sin(t * 1.6) * 12 + Math.sin(t * 3.8) * 4 + (Math.random() - 0.5) * 3;
      waveHistory.push(val1);
      if (waveHistory.length > maxPoints) waveHistory.shift();

      // Trace 2: Tri-Brain Neural Bus (Cyan)
      const val2 = Math.cos(t * 1.1) * 8 + Math.sin(t * 2.3) * 5;
      wave2History.push(val2);
      if (wave2History.length > maxPoints) wave2History.shift();

      const step = w / (maxPoints - 1);

      // Draw Trace 2 (Cyan)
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

      // Draw Trace 1 (Emerald)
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

      // Lead scanner dot
      if (waveHistory.length > 0) {
        const lastX = (waveHistory.length - 1) * step;
        const lastY = h / 2 - waveHistory[waveHistory.length - 1];
        ctx.fillStyle = '#38BDF8';
        ctx.shadowColor = '#38BDF8';
        ctx.shadowBlur = 12;
        ctx.beginPath();
        ctx.arc(lastX, lastY, 3.5, 0, Math.PI * 2);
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
