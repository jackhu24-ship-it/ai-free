# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Commander Xiaomi Physical Vision & Acoustic Sensory Station
(PG-MOD-XIAOMI-CYBER-SENSE-01)
Architecture:
1. 100vh Single-Screen Layout: Camera (Left) + Massive Live Acoustic Oscilloscope (Right).
2. Continuous Neon Cyber Wave (預設動態霓虹波形): Waveform dances continuously on page load.
3. 💬 Dedicated Commander Xiaomi Dialogue Terminal (小米回話訊息欄):
   - Shows Sovereign Voice/Text Inputs vs Commander Xiaomi's Official Replies.
   - Built-in Web Speech API STT (自動語音辨識轉文字).
   - Instant Text Input & One-click Quick Voice Command Chips.
   - Audio sync: Speaks aloud in Xiaomi's official signature voice (zh-TW-HsiaoYuNeural).
4. Decoupled Camera & Mic acquisition with detailed diagnostics.
"""

XIAOMI_CYBER_VISION_HTML = r"""<!DOCTYPE html>
<html lang="zh-TW">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no"/>
<title>PHANToM GRID // 小米物理視聽神經感測台 (Vision & Acoustic Oscilloscope)</title>
<style>
  :root {
    --bg-dark: #070a0e;
    --panel-bg: #0d1219;
    --panel-card: #131b26;
    --cyan: #00E5FF;
    --emerald: #10B981;
    --gold: #FBBF24;
    --pink: #F43F5E;
    --purple: #A855F7;
    --text-white: #FFFFFF;
    --text-dim: #94A3B8;
    --border: rgba(56, 189, 248, 0.25);
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    background: var(--bg-dark);
    color: var(--text-white);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Microsoft JhengHei", sans-serif;
    padding: 10px 14px;
    height: 100vh;
    overflow-x: hidden;
  }
  .header-bar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 8px 14px;
    background: var(--panel-bg);
    border: 1px solid var(--border);
    border-radius: 8px;
    margin-bottom: 10px;
  }
  .header-left {
    display: flex;
    align-items: center;
    gap: 10px;
  }
  .header-left h1 {
    font-size: 16px;
    color: var(--cyan);
    display: flex;
    align-items: center;
    gap: 6px;
  }
  .tag-badge {
    background: rgba(0, 229, 255, 0.15);
    border: 1px solid var(--cyan);
    color: var(--cyan);
    padding: 2px 7px;
    border-radius: 4px;
    font-size: 11px;
    font-weight: 700;
  }
  
  /* 50/50 DUAL COLUMN LAYOUT */
  .grid-layout {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 12px;
    align-items: start;
  }
  @media (max-width: 900px) {
    .grid-layout { grid-template-columns: 1fr; }
  }

  /* LEFT: CAMERA & CONTROLS */
  .camera-card {
    background: var(--panel-bg);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 10px;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }
  .canvas-wrapper {
    position: relative;
    width: 100%;
    aspect-ratio: 16/9;
    max-height: 280px;
    background: #000;
    border-radius: 6px;
    overflow: hidden;
    border: 1px solid rgba(0, 229, 255, 0.3);
  }
  video { display: none; }
  #vision-canvas {
    width: 100%;
    height: 100%;
    display: block;
    object-fit: cover;
  }

  /* Laser Scan Animation */
  .laser-line {
    position: absolute;
    left: 0;
    right: 0;
    height: 2px;
    background: linear-gradient(90deg, transparent, var(--emerald), #fff, var(--emerald), transparent);
    box-shadow: 0 0 10px var(--emerald), 0 0 20px var(--emerald);
    animation: scanMove 3s infinite linear;
    pointer-events: none;
  }
  @keyframes scanMove {
    0% { top: 0%; opacity: 0.8; }
    50% { top: 100%; opacity: 1; }
    100% { top: 0%; opacity: 0.8; }
  }

  .corner {
    position: absolute;
    width: 14px;
    height: 14px;
    border: 2px solid var(--cyan);
    pointer-events: none;
  }
  .c-tl { top: 8px; left: 8px; border-right: none; border-bottom: none; }
  .c-tr { top: 8px; right: 8px; border-left: none; border-bottom: none; }
  .c-bl { bottom: 8px; left: 8px; border-right: none; border-top: none; }
  .c-br { bottom: 8px; right: 8px; border-left: none; border-top: none; }

  /* RIGHT: MASSIVE SOUND WAVE OSCILLOSCOPE & DIALOGUE TERMINAL */
  .oscilloscope-panel {
    background: var(--panel-bg);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 12px;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  .osc-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  .osc-title {
    font-size: 13px;
    font-weight: 800;
    color: var(--cyan);
    display: flex;
    align-items: center;
    gap: 6px;
    letter-spacing: 0.5px;
  }
  .osc-status-pill {
    padding: 3px 10px;
    border-radius: 20px;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 0.5px;
    display: flex;
    align-items: center;
    gap: 6px;
    background: rgba(0, 229, 255, 0.12);
    border: 1px solid var(--cyan);
    color: var(--cyan);
    transition: all 0.2s ease;
  }
  .osc-status-pill.hearing {
    background: rgba(244, 63, 94, 0.25);
    border-color: var(--pink);
    color: var(--pink);
    box-shadow: 0 0 14px rgba(244, 63, 94, 0.6);
    animation: pulseBadge 0.6s infinite alternate;
  }
  @keyframes pulseBadge {
    0% { transform: scale(1); }
    100% { transform: scale(1.05); }
  }

  /* HIGH-RES WAVEFORM DISPLAY */
  .waveform-canvas-wrap {
    position: relative;
    width: 100%;
    height: 125px;
    background: #03060a;
    border-radius: 6px;
    border: 1px solid rgba(0, 229, 255, 0.4);
    box-shadow: inset 0 0 20px rgba(0, 229, 255, 0.1);
    overflow: hidden;
  }
  #waveform-canvas {
    width: 100%;
    height: 100%;
    display: block;
  }
  .osc-grid-overlay {
    position: absolute;
    inset: 0;
    background-image: 
      linear-gradient(rgba(0, 229, 255, 0.08) 1px, transparent 1px),
      linear-gradient(90deg, rgba(0, 229, 255, 0.08) 1px, transparent 1px);
    background-size: 20px 20px;
    pointer-events: none;
  }
  .center-axis {
    position: absolute;
    left: 0;
    right: 0;
    top: 50%;
    height: 1px;
    background: rgba(0, 229, 255, 0.25);
    pointer-events: none;
  }

  /* VU METER LEVEL BAR */
  .vu-bar-container {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 11px;
    font-family: Consolas, monospace;
    color: var(--text-dim);
  }
  .vu-track {
    flex: 1;
    height: 8px;
    background: rgba(255, 255, 255, 0.08);
    border-radius: 4px;
    overflow: hidden;
    position: relative;
    border: 1px solid rgba(255, 255, 255, 0.1);
  }
  .vu-fill {
    height: 100%;
    width: 15%;
    background: linear-gradient(90deg, var(--emerald) 0%, var(--gold) 70%, var(--pink) 100%);
    border-radius: 4px;
    transition: width 0.05s ease-out;
  }

  /* DEDICATED DIALOGUE TERMINAL / MESSAGE LOG BAR (小米回話訊息欄) */
  .dialogue-card {
    background: #05080d;
    border: 1px solid rgba(16, 185, 129, 0.35);
    border-radius: 8px;
    padding: 10px;
    display: flex;
    flex-direction: column;
    gap: 8px;
    box-shadow: 0 0 16px rgba(16, 185, 129, 0.08);
  }
  .dialogue-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1px solid rgba(16, 185, 129, 0.2);
    padding-bottom: 5px;
  }
  .dialogue-title {
    font-size: 12px;
    font-weight: 800;
    color: var(--emerald);
    display: flex;
    align-items: center;
    gap: 6px;
  }
  .stt-beacon {
    font-size: 10px;
    padding: 2px 7px;
    border-radius: 10px;
    background: rgba(16, 185, 129, 0.15);
    border: 1px solid var(--emerald);
    color: var(--emerald);
    font-weight: 700;
  }
  .chat-stream-box {
    height: 150px;
    overflow-y: auto;
    display: flex;
    flex-direction: column;
    gap: 8px;
    padding-right: 4px;
  }
  .chat-msg {
    display: flex;
    flex-direction: column;
    gap: 3px;
    font-size: 12px;
    line-height: 1.5;
    padding: 7px 10px;
    border-radius: 6px;
    animation: fadeInMsg 0.25s ease-out;
  }
  @keyframes fadeInMsg {
    from { opacity: 0; transform: translateY(4px); }
    to { opacity: 1; transform: translateY(0); }
  }
  .chat-msg.sovereign {
    background: rgba(251, 191, 36, 0.08);
    border-left: 3px solid var(--gold);
    align-self: flex-start;
    width: 95%;
  }
  .chat-msg.xiaomi {
    background: rgba(16, 185, 129, 0.1);
    border-left: 3px solid var(--emerald);
    align-self: flex-start;
    width: 98%;
  }
  .msg-sender {
    font-size: 11px;
    font-weight: 800;
    display: flex;
    align-items: center;
    gap: 5px;
  }
  .msg-sender.sovereign { color: var(--gold); }
  .msg-sender.xiaomi { color: var(--emerald); }
  .msg-body {
    color: #F1F5F9;
  }

  /* Quick action chips & input bar */
  .quick-chips-row {
    display: flex;
    gap: 5px;
    flex-wrap: wrap;
  }
  .chip-btn {
    padding: 3px 8px;
    font-size: 11px;
    font-weight: 700;
    border-radius: 12px;
    border: 1px solid rgba(255, 255, 255, 0.15);
    background: rgba(255, 255, 255, 0.05);
    color: var(--text-dim);
    cursor: pointer;
    transition: all 0.15s;
  }
  .chip-btn:hover {
    background: rgba(0, 229, 255, 0.2);
    border-color: var(--cyan);
    color: var(--cyan);
  }
  .chat-input-row {
    display: flex;
    gap: 6px;
  }
  .chat-input {
    flex: 1;
    background: #090e16;
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 6px 10px;
    color: #FFF;
    font-size: 12px;
    outline: none;
  }
  .chat-input:focus {
    border-color: var(--emerald);
    box-shadow: 0 0 8px rgba(16, 185, 129, 0.3);
  }

  /* Control buttons */
  .control-row {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
  }
  .action-btn {
    padding: 7px 12px;
    font-size: 11px;
    font-weight: 700;
    border: 1px solid var(--border);
    background: rgba(255, 255, 255, 0.05);
    color: var(--text-white);
    border-radius: 6px;
    cursor: pointer;
    transition: all 0.2s;
    display: flex;
    align-items: center;
    gap: 6px;
  }
  .action-btn:hover { background: rgba(255, 255, 255, 0.14); transform: translateY(-1px); }
  .action-btn.emerald { border-color: var(--emerald); color: var(--emerald); background: rgba(16, 185, 129, 0.15); }
  .action-btn.emerald:hover { background: rgba(16, 185, 129, 0.3); box-shadow: 0 0 10px rgba(16, 185, 129, 0.4); }
  .action-btn.gold { border-color: var(--gold); color: var(--gold); background: rgba(251, 191, 36, 0.15); }
  .action-btn.pink { border-color: var(--pink); color: var(--pink); background: rgba(244, 63, 94, 0.15); }

  /* Metrics Grid */
  .metric-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 6px;
  }
  .metric-box {
    background: var(--panel-card);
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 6px;
    padding: 5px 7px;
  }
  .metric-label {
    font-size: 9px;
    color: var(--text-dim);
    margin-bottom: 2px;
  }
  .metric-value {
    font-size: 12px;
    font-weight: 800;
    font-family: Consolas, monospace;
  }
  .metric-value.cyan { color: var(--cyan); }
  .metric-value.emerald { color: var(--emerald); }
  .metric-value.gold { color: var(--gold); }
  .metric-value.pink { color: var(--pink); }
</style>
</head>
<body>

  <!-- HEADER BAR -->
  <div class="header-bar">
    <div class="header-left">
      <h1><span>👁️🎙️</span> 小米物理視聽神經感測台 (Cyber Sight & Live Oscilloscope)</h1>
      <span class="tag-badge" style="border-color:var(--emerald);color:var(--emerald);">60 FPS 視聽雙軌</span>
      <span class="tag-badge" style="border-color:var(--gold);color:var(--gold);">小米雙向回話訊息欄</span>
    </div>
    <div style="display:flex;gap:6px;">
      <button class="action-btn" onclick="window.open('/hud', '_blank')">🖥️ 7吋戰情台</button>
      <button class="action-btn gold" onclick="window.open('/sovereign_voice_chamber', '_blank')" style="border-color:#f59e0b;color:#fde68a;">🎙️ 哥的聲音記錄室</button>
      <button class="action-btn emerald" onclick="window.open('/hearing_studio', '_blank')">🎙️ 聽覺學習室</button>
      <button class="action-btn cyan" onclick="window.open('/vision_studio', '_blank')">👁️ 視覺學習室</button>
      <button class="action-btn pink" onclick="window.open('/voice_studio', '_blank')">🗣️ 發聲學習室</button>
    </div>
  </div>

  <div class="grid-layout">
    <!-- LEFT COLUMN: CAMERA & SENSORY CONTROLS -->
    <div class="camera-card">
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <span style="font-size:12px;font-weight:700;color:var(--cyan);">📹 筆電鏡頭即時光學畫面</span>
        <span id="cam-status" style="font-size:11px;color:var(--text-dim);">鏡頭待命</span>
      </div>

      <div class="canvas-wrapper" id="canvas-wrap">
        <video id="webcam-video" autoplay playsinline muted></video>
        <canvas id="vision-canvas"></canvas>
        <div class="laser-line" id="laser"></div>
        <div class="corner c-tl"></div>
        <div class="corner c-tr"></div>
        <div class="corner c-bl"></div>
        <div class="corner c-br"></div>
      </div>

      <div class="control-row">
        <button id="sense-toggle-btn" class="action-btn emerald" onclick="toggleSensors()">🚀 點火啟動 (鏡頭 ＋ 麥克風)</button>
        <button class="action-btn gold" onclick="testEchoWithWave()">🗣️ 聽小米官方聲音</button>
        <button id="btn-toggle-gate" class="action-btn" onclick="toggleNoiseGate()" style="background:#065f46;border:1px solid #10b981;color:#10b981;">🛡️ 雜音硬過濾: 啟動中</button>
        <button class="action-btn emerald" onclick="startVoiceEnrollment()" style="background:#1e3a8a;border:1px solid #3b82f6;color:#93c5fd;">🎙️ 採集霸丸哥聲紋 (3秒)</button>
      </div>

      <!-- METRICS GRID -->
      <div class="metric-grid">
        <div class="metric-box">
          <div class="metric-label">統帥在席判定</div>
          <div class="metric-value emerald" id="val-presence">待命中...</div>
        </div>
        <div class="metric-box">
          <div class="metric-label">環境光 Lux</div>
          <div class="metric-value cyan" id="val-lux">0.0</div>
        </div>
        <div class="metric-box">
          <div class="metric-label">運動向量 J</div>
          <div class="metric-value gold" id="val-motion">0.000</div>
        </div>
        <div class="metric-box">
          <div class="metric-label">光學 FPS</div>
          <div class="metric-value emerald" id="val-fps">60.0</div>
        </div>
      </div>
    </div>

    <!-- RIGHT COLUMN: MASSIVE LIVE ACOUSTIC OSCILLOSCOPE + XIAOMI DIALOGUE TERMINAL -->
    <div class="oscilloscope-panel" id="osc-panel">
      <div class="osc-header">
        <div class="osc-title">
          <span>🎛️ 即時聲波圖式示波器 (LIVE ACOUSTIC OSCILLOSCOPE)</span>
        </div>
        <div class="osc-status-pill" id="osc-status-pill">
          <span id="osc-status-dot">🌊</span>
          <span id="osc-status-text">動態聲波運算中 (待命收音)</span>
        </div>
      </div>

      <!-- 60FPS WAVEFORM CANVAS -->
      <div class="waveform-canvas-wrap">
        <div class="osc-grid-overlay"></div>
        <div class="center-axis"></div>
        <canvas id="waveform-canvas"></canvas>
      </div>

      <!-- LIVE VU METER -->
      <div class="vu-bar-container">
        <span>VU METER</span>
        <div class="vu-track">
          <div class="vu-fill" id="vu-fill"></div>
        </div>
        <span id="vu-db-text">-52.0 dB</span>
      </div>

      <!-- 💬 DEDICATED COMMANDER XIAOMI DIALOGUE TERMINAL (小米回話訊息欄) -->
      <div class="dialogue-card">
        <div class="dialogue-header">
          <div class="dialogue-title">
            <span>💬 小米即時回話對話欄 (COMMANDER XIAOMI DIALOGUE STREAM)</span>
          </div>
          <div class="stt-beacon" id="stt-beacon">🎙️ 語音偵聽就緒</div>
        </div>

        <!-- SCROLLABLE CHAT MESSAGES -->
        <div class="chat-stream-box" id="chat-stream">
          <div class="chat-msg xiaomi">
            <div class="msg-sender xiaomi">👩‍💼 全軍正任指揮官兼秘書長小米 (官方真身)</div>
            <div class="msg-body">「報告最高統帥霸丸哥！物理視聽神經感測儀已就緒！麥克風示波器聲波正在歡樂跳動。哥隨時對著筆電說話，小米就會在此即時顯示並語音回話向您報告！」</div>
          </div>
        </div>

        <!-- QUICK PROMPT CHIPS -->
        <div class="quick-chips-row">
          <button class="chip-btn" onclick="sendQuickCommand('戰情報告')">📊 戰況匯報</button>
          <button class="chip-btn" onclick="sendQuickCommand('統帥辛苦了')">🍵 統帥辛苦了</button>
          <button class="chip-btn" onclick="sendQuickCommand('海關審查')">🛡️ 海關放行</button>
          <button class="chip-btn" onclick="sendQuickCommand('賽事進度')">🏆 賽事出征</button>
          <button class="chip-btn" onclick="sendQuickCommand('阻尼防禦')">⚡ 剛性阻尼</button>
          <button class="chip-btn" onclick="sendQuickCommand('小米有聽到嗎')">🔊 聽覺回執</button>
        </div>

        <!-- CHAT INPUT BAR -->
        <div class="chat-input-row">
          <input type="text" id="chat-input" class="chat-input" placeholder="對小米說話，或在此輸入指令按下 Enter..." onkeydown="if(event.key==='Enter') sendManualInput()"/>
          <button class="action-btn emerald" onclick="sendManualInput()">💬 送出</button>
        </div>
      </div>
    </div>
  </div>

<script>
  let videoEl = document.getElementById('webcam-video');
  let canvas = document.getElementById('vision-canvas');
  let ctx = canvas.getContext('2d', { willReadFrequently: true });
  let waveCanvas = document.getElementById('waveform-canvas');
  let wctx = waveCanvas.getContext('2d');

  let isSensorsRunning = false;
  let mediaStream = null;
  let audioContext = null;
  let analyser = null;
  let audioSource = null;
  let timeDomainData = null;
  let frequencyData = null;

  let frameCount = 0;
  let lastFpsTime = performance.now();
  let currentFps = 60.0;
  let currentDb = -52.0;
  let isSpeaking = false;
  let peakAmpPercent = 12.5;

  let standbyPhase = 0;
  let recognition = null;

  function resizeWaveCanvas() {
    waveCanvas.width = waveCanvas.parentElement.clientWidth || 500;
    waveCanvas.height = waveCanvas.parentElement.clientHeight || 125;
  }
  window.addEventListener('resize', resizeWaveCanvas);
  resizeWaveCanvas();

  // CONTINUOUS 60FPS WAVEFORM RENDER LOOP
  function animateWaveform(now) {
    resizeWaveCanvas();
    const ww = waveCanvas.width;
    const wh = waveCanvas.height;
    wctx.clearRect(0, 0, ww, wh);

    if (analyser && timeDomainData && isSensorsRunning) {
      analyser.getByteTimeDomainData(timeDomainData);
      analyser.getByteFrequencyData(frequencyData);

      // FFT Bars
      const numBars = 32;
      const barW = ww / numBars;
      for (let b = 0; b < numBars; b++) {
        const val = frequencyData[b * 4] || 0;
        const barH = (val / 255) * (wh * 0.7);
        wctx.fillStyle = val > 120 ? 'rgba(244, 63, 94, 0.3)' : 'rgba(0, 229, 255, 0.15)';
        wctx.fillRect(b * barW + 1, wh - barH, barW - 2, barH);
      }

      // Time Domain Wave
      let minVal = 255, maxVal = 0, sumSquares = 0;
      wctx.lineWidth = 3;
      wctx.beginPath();
      const sliceWidth = ww * 1.0 / timeDomainData.length;
      let x = 0;

      for (let i = 0; i < timeDomainData.length; i++) {
        const v = timeDomainData[i];
        if (v < minVal) minVal = v;
        if (v > maxVal) maxVal = v;
        const norm = (v - 128) / 128.0;
        sumSquares += norm * norm;

        const y = (v / 255.0) * wh;
        if (i === 0) wctx.moveTo(x, y);
        else wctx.lineTo(x, y);
        x += sliceWidth;
      }

      const rms = Math.sqrt(sumSquares / timeDomainData.length);
      const ampPeak = ((maxVal - minVal) / 255.0) * 100;
      peakAmpPercent = ampPeak;
      currentDb = rms > 0.001 ? Math.round(20 * Math.log10(rms)) : -90;

      isSpeaking = (ampPeak > 6.0 || currentDb > -36);

      if (isSpeaking) {
        wctx.strokeStyle = '#F43F5E';
        wctx.shadowColor = '#F43F5E';
        wctx.shadowBlur = 16;
      } else {
        wctx.strokeStyle = '#00E5FF';
        wctx.shadowColor = '#00E5FF';
        wctx.shadowBlur = 8;
      }
      wctx.stroke();
      wctx.shadowBlur = 0;

      // Status pill
      const pill = document.getElementById('osc-status-pill');
      if (isSpeaking) {
        pill.className = 'osc-status-pill hearing';
        document.getElementById('osc-status-dot').textContent = '🔴';
        document.getElementById('osc-status-text').textContent = `聽見統帥聲音！ (${ampPeak.toFixed(0)}% • ${currentDb} dB)`;
      } else {
        pill.className = 'osc-status-pill';
        document.getElementById('osc-status-dot').textContent = '🟢';
        document.getElementById('osc-status-text').textContent = `小米聆聽中... (底噪: ${currentDb} dB)`;
      }

      const vuPercent = Math.min(100, Math.max(0, (currentDb + 60) * (100 / 60)));
      document.getElementById('vu-fill').style.width = vuPercent + '%';
      document.getElementById('vu-db-text').textContent = currentDb + ' dB';
    } else {
      standbyPhase += 0.04;
      wctx.lineWidth = 2.5;
      wctx.strokeStyle = '#00E5FF';
      wctx.shadowColor = '#00E5FF';
      wctx.shadowBlur = 10;
      wctx.beginPath();

      const points = 120;
      for (let i = 0; i < points; i++) {
        const x = (i / points) * ww;
        const wave1 = Math.sin((i * 0.15) + standbyPhase) * (wh * 0.15);
        const wave2 = Math.cos((i * 0.25) - standbyPhase * 1.5) * (wh * 0.08);
        const y = (wh / 2) + wave1 + wave2;
        if (i === 0) wctx.moveTo(x, y);
        else wctx.lineTo(x, y);
      }
      wctx.stroke();
      wctx.shadowBlur = 0;

      const simVu = 12 + Math.sin(standbyPhase) * 6;
      document.getElementById('vu-fill').style.width = simVu + '%';
    }

    requestAnimationFrame(animateWaveform);
  }
  requestAnimationFrame(animateWaveform);

  // START SENSORS & SPEECH-TO-TEXT
  async function toggleSensors() {
    const btn = document.getElementById('sense-toggle-btn');
    if (isSensorsRunning) {
      if (mediaStream) {
        mediaStream.getTracks().forEach(t => t.stop());
        mediaStream = null;
      }
      if (audioContext && audioContext.state !== 'closed') {
        audioContext.close();
        audioContext = null;
      }
      if (recognition) {
        try { recognition.stop(); } catch(e){}
      }
      isSensorsRunning = false;
      btn.textContent = '🚀 點火啟動 (鏡頭 ＋ 麥克風)';
      btn.classList.remove('gold');
      btn.classList.add('emerald');
      document.getElementById('cam-status').textContent = '鏡頭離線';
      document.getElementById('osc-status-text').textContent = '動態聲波運算中 (待命收音)';
      addChatMessage("xiaomi", "「報告最高統帥！感測器已安全卸載關閉。」");
      return;
    }

    let hasCam = false, hasMic = false;

    // Try Camera
    try {
      const vStream = await navigator.mediaDevices.getUserMedia({ video: true });
      mediaStream = vStream;
      videoEl.srcObject = vStream;
      await videoEl.play();
      hasCam = true;
      document.getElementById('cam-status').textContent = '🟢 鏡頭 60FPS 在線';
      document.getElementById('cam-status').style.color = 'var(--emerald)';
    } catch (vErr) {
      console.warn("Camera error:", vErr);
    }

    // Try Mic
    try {
      const aStream = await navigator.mediaDevices.getUserMedia({ audio: true });
      if (!mediaStream) mediaStream = aStream;
      else aStream.getAudioTracks().forEach(t => mediaStream.addTrack(t));

      audioContext = new (window.AudioContext || window.webkitAudioContext)();
      if (audioContext.state === 'suspended') await audioContext.resume();

      analyser = audioContext.createAnalyser();
      analyser.fftSize = 1024;
      audioSource = audioContext.createMediaStreamSource(aStream);
      audioSource.connect(analyser);

      timeDomainData = new Uint8Array(analyser.fftSize);
      frequencyData = new Uint8Array(analyser.frequencyBinCount);
      hasMic = true;

      // Start Web Speech STT Recognition
      initSpeechRecognition();
    } catch (aErr) {
      console.warn("Mic error:", aErr);
    }

    if (hasCam || hasMic) {
      isSensorsRunning = true;
      btn.textContent = '🛑 關閉視聽感測器';
      btn.classList.remove('emerald');
      btn.classList.add('gold');
      addChatMessage("xiaomi", "「報告最高統帥！筆電視聽神經雙通道已成功點火！示波器聲波已就緒，請霸丸哥下達指令！」");
      if (hasCam) requestAnimationFrame(processVideoLoop);
    } else {
      alert('請確認瀏覽器網址列左側是否有設為允許！');
    }
  }

  
  let isNoiseGateActive = true;
  let isListeningActive = true;
  const SOVEREIGN_HOTWORDS = ['小米', '霸丸哥', '統帥', '開工', '過河', '啟動', '關閉', '測試', '戰況', '海關', '你好', '收到', '鏡頭', '攝影機', '聽覺', '視覺'];

  function toggleNoiseGate() {
    isNoiseGateActive = !isNoiseGateActive;
    const btn = document.getElementById('btn-toggle-gate');
    if (btn) {
      btn.textContent = isNoiseGateActive ? '🛡️ 雜音硬過濾: 啟動中 (非指令靜音)' : '⚠️ 雜音過濾: 已關閉 (全時監聽)';
      btn.style.color = isNoiseGateActive ? '#10b981' : '#f59e0b';
      btn.style.borderColor = isNoiseGateActive ? '#10b981' : '#f59e0b';
    }
  }

  function toggleSpeechListening() {
    isListeningActive = !isListeningActive;
    const btn = document.getElementById('btn-toggle-listen');
    if (btn) {
      btn.textContent = isListeningActive ? '🎙️ 語音偵聽: 在線' : '🔇 語音偵聽: 已靜音';
      btn.style.color = isListeningActive ? '#38bdf8' : '#94a3b8';
    }
    const beacon = document.getElementById('stt-beacon');
    if (beacon) {
      beacon.textContent = isListeningActive ? '🟢 正在聆聽統帥指令 (雜音硬門禁在線)...' : '🔇 語音偵聽已暫停';
    }
  }

  // SPEECH-TO-TEXT WITH 3-LAYER NOISE GATE (RULE 247)
  function initSpeechRecognition() {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      document.getElementById('stt-beacon').textContent = '🎙️ 語音偵聽就緒 (手動輸入支援)';
      return;
    }

    recognition = new SpeechRecognition();
    recognition.lang = 'zh-TW';
    recognition.continuous = true;
    recognition.interimResults = false;

    recognition.onstart = () => {
      const beacon = document.getElementById('stt-beacon');
      if (beacon) {
        beacon.textContent = '🟢 正在聆聽統帥指令 (雜音硬門禁在線)...';
        beacon.style.borderColor = 'var(--emerald)';
        beacon.style.color = 'var(--emerald)';
      }
    };

    recognition.onresult = (event) => {
      if (!isListeningActive) return;
      
      // HARD ECHO SUPPRESSION: If Xiaomi is speaking out loud or recently finished (<1500ms), DISCARD!
      if (isXiaomiSpeakingAudio || (Date.now() - xiaomiSpeechFinishedTimestamp < 1500)) {
        console.log('[ANTI-ECHO] Xiaomi is speaking or tail echo settling, discarded loopback audio.');
        return;
      }

      const lastResult = event.results[event.results.length - 1];
      if (lastResult.isFinal) {
        const spokenText = lastResult[0].transcript.trim();
        if (!spokenText) return;

        // ANTI-TAIL-ECHO CONTENT GATE: If spoken text matches any part of Xiaomi's own recent speech, 100% DISCARD!
        if (isEchoOfXiaomi(spokenText)) {
          console.log('[ANTI-ECHO-MATCH] Filtered Xiaomi tail phrase echo:', spokenText);
          return;
        }

        // RULE 249 HYSTERESIS MAR GATE: Allow if mouth was open within last 2500ms OR open now OR audio above floor
        const mouthActiveRecent = (Date.now() - lastMouthOpenTimestamp < 2500);
        if (!isPhysicalMouthOpen && !mouthActiveRecent && currentMAR < 0.13) {
          console.log('[RULE-249-LIP-GATE] Mouth closed & no recent lip movement, discarded noise:', spokenText);
          const beacon = document.getElementById('stt-beacon');
          if (beacon) {
            beacon.textContent = '🛡️ 已過濾背景雜音: 「' + spokenText + '」 (嘴唇未開，100% 物理靜音)';
            beacon.style.borderColor = 'var(--emerald)';
            beacon.style.color = 'var(--emerald)';
          }
          return;
        }

        // RULE 249 FREEDOM OF SPEECH: Since MAR lip gate is active, ALL spoken words are sovereign speech!
        console.log('[SOVEREIGN-SPEECH-ACCEPTED] Mouth opened & spoken:', spokenText);
        const beacon = document.getElementById('stt-beacon');
        if (beacon) {
          beacon.textContent = '🗣️ 接收到統帥發話: 「' + spokenText + '」 (小米正在思考回應...)';
          beacon.style.borderColor = 'var(--gold)';
          beacon.style.color = 'var(--gold)';
        }

        // Passed gate: Sovereign authenticated speech liberated
        handleSovereignInput(spokenText);
      }
    };

    recognition.onerror = (e) => {
      console.log('STT Error:', e.error);
    };

    recognition.onend = () => {
      if (isSensorsRunning && isListeningActive) {
        try { recognition.start(); } catch(e){}
      }
    };

    try { recognition.start(); } catch(e){}
  }

  // DIALOGUE MANAGEMENT
  function addChatMessage(role, text) {
    const stream = document.getElementById('chat-stream');
    const msg = document.createElement('div');
    msg.className = `chat-msg ${role}`;

    const sender = document.createElement('div');
    sender.className = `msg-sender ${role}`;
    if (role === 'sovereign') {
      sender.textContent = '🎖️ 最高統帥 (霸丸哥)';
    } else {
      sender.textContent = '👩‍💼 全軍指揮官兼秘書長小米 (官方真身)';
    }

    const body = document.createElement('div');
    body.className = 'msg-body';
    body.textContent = text;

    msg.appendChild(sender);
    msg.appendChild(body);
    stream.appendChild(msg);
    stream.scrollTop = stream.scrollHeight;
  }

  async function handleSovereignInput(text) {
    addChatMessage('sovereign', text);

    // Dynamic Live Camera Frame Ingress (320x240 compressed JPEG Base64)
    let liveImageBase64 = null;
    try {
      const vid = document.getElementById('webcam-video');
      if (vid && vid.videoWidth && isSensorsRunning) {
        const snap = document.createElement('canvas');
        snap.width = 320;
        snap.height = 240;
        const sCtx = snap.getContext('2d');
        sCtx.drawImage(vid, 0, 0, 320, 240);
        const dataUrl = snap.toDataURL('image/jpeg', 0.7);
        liveImageBase64 = dataUrl.split(',')[1];
      }
    } catch(err) {
      console.warn("Live frame capture error:", err);
    }

    // Call Real-Time Dynamic Brain via /api/xiaomi_chat (Vision + Web Search + Groq LPU)
    try {
      const resp = await fetch('/api/xiaomi_chat', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ prompt: text, image: liveImageBase64 })
      });
      const data = await resp.json();
      const reply = data.reply || ("報告最高統帥！小米已收到指令，正在為霸丸哥處理！");
      addChatMessage('xiaomi', reply);
      speakXiaomiVoice(reply);
    } catch (err) {
      console.warn("Chat fetch error:", err);
      const fallback = `報告最高統帥霸丸哥！小米聽到您說：『${text}』！全艦指標全綠正常，小米隨時待命！`;
      addChatMessage('xiaomi', fallback);
      speakXiaomiVoice(fallback);
    }
  }

  
  // UNIFIED OFFICIAL BROADCAST VOICE (zh-TW-HsiaoYuNeural)
  function speakXiaomiVoice(text) {
    if (!text) return;
    if (window.currentXiaomiAudio) {
      try { window.currentXiaomiAudio.pause(); } catch(e){}
    }
    const clean = text.replace(/[「」『』*#_~]/g, '').trim();
    if (!clean) return;
    
    // Register to anti-echo memory bank
    recordXiaomiSpeech(clean);

    // Stop recognition while Xiaomi speaks to physically isolate mic
    isXiaomiSpeakingAudio = true;
    if (recognition) {
      try { recognition.abort(); } catch(e){}
    }

    const audioUrl = '/api/xiaomi_voice?text=' + encodeURIComponent(clean) + '&t=' + Date.now();
    const audio = new Audio(audioUrl);
    window.currentXiaomiAudio = audio;
    
    const releaseMic = () => {
      xiaomiSpeechFinishedTimestamp = Date.now();
      // 1200ms physical damping guard for room acoustic echo dissipation
      setTimeout(() => {
        isXiaomiSpeakingAudio = false;
        if (isSensorsRunning && isListeningActive && recognition) {
          try { recognition.start(); } catch(e){}
        }
      }, 1200);
    };

    audio.onended = releaseMic;
    audio.onerror = releaseMic;
    audio.play().catch(e => {
      console.warn('Official audio play error:', e);
      releaseMic();
    });
  }

  function speakWebSpeech(text) {
    speakXiaomiVoice(text);
  }

  function sendQuickCommand(cmd) {
    handleSovereignInput(cmd);
  }

  function sendManualInput() {
    const input = document.getElementById('chat-input');
    const val = input.value.trim();
    if (!val) return;
    input.value = '';
    handleSovereignInput(val);
  }

  
  function testEchoWithWave() {
    const audio = new Audio('/api/xiaomi_voice?intent=combat&t=' + Date.now());
    audio.play().catch(e => console.warn(e));
    const banner = document.getElementById('stt-beacon');
    if (banner) {
      banner.textContent = '🗣️ 正在播放小米官方真身語音 (zh-TW-HsiaoYuNeural)！';
    }
  }

  // SOVEREIGN VOICE ENROLLMENT (RULE 247)
  async function startVoiceEnrollment() {
    const beacon = document.getElementById('stt-beacon');
    if (beacon) {
      beacon.textContent = '🎙️ [聲紋採集] 請對麥克風說話 3 秒（例如：「小米開工，我是最高統帥霸丸哥」）...';
      beacon.style.color = '#f59e0b';
    }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const aCtx = new (window.AudioContext || window.webkitAudioContext)();
      const src = aCtx.createMediaStreamSource(stream);
      const analyser = aCtx.createAnalyser();
      analyser.fftSize = 64;
      src.connect(analyser);

      const frames = [];
      const startTime = Date.now();
      const interval = setInterval(function() {
        const data = new Float32Array(analyser.frequencyBinCount);
        analyser.getFloatFrequencyData(data);
        const vec = [];
        let sumSq = 0;
        for (let i = 0; i < data.length; i++) {
          let val = (data[i] + 100) / 70;
          if (val < 0) val = 0;
          vec.push(val);
          sumSq += val * val;
        }
        const norm = Math.sqrt(sumSq) || 1.0;
        frames.push(vec.map(v => v / norm));

        if (Date.now() - startTime >= 3500) {
          clearInterval(interval);
          stream.getTracks().forEach(t => t.stop());
          aCtx.close();

          const dims = frames[0].length;
          const avg = new Array(dims).fill(0.0);
          frames.forEach(f => { for (let i = 0; i < dims; i++) avg[i] += f[i]; });
          for (let i = 0; i < dims; i++) avg[i] /= frames.length;

          fetch('/api/biometric/enroll', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ vector: avg })
          }).then(r => r.json()).then(res => {
            if (beacon) {
              beacon.textContent = '✅ ' + res.msg + ' 霸丸哥專屬聲紋已固化！';
              beacon.style.color = '#10b981';
            }
            const enrolledAudio = new Audio('/api/xiaomi_voice?intent=voice_enrolled&t=' + Date.now());
            enrolledAudio.play().catch(e => console.warn(e));
          });
        }
      }, 100);
    } catch(err) {
      if (beacon) {
        beacon.textContent = '❌ 採集失敗：無法取得麥克風 (' + err.message + ')';
        beacon.style.color = '#ef4444';
      }
    }
  }



    // DYNAMIC BIOMETRIC OPTICAL TRACKER (RULE 249 DYNAMIC SCALE & CENTROID LOCK)
    const trackerCanvas = document.createElement('canvas');
    trackerCanvas.width = 160;
    trackerCanvas.height = 120;
    const tCtx = trackerCanvas.getContext('2d', { willReadFrequently: true });

    // Smooth state filter for Face Bounding Box [x, y, w, h]
    let smoothedFace = { x: 0.18, y: 0.08, w: 0.64, h: 0.84, init: false };

    function trackFaceBoundingBox(videoEl, canvasW, canvasH) {
      if (!videoEl.videoWidth || !videoEl.videoHeight) {
        return smoothedFace;
      }
      
      // Draw small frame for instant 60 FPS skin centroid & scale calculation
      tCtx.drawImage(videoEl, 0, 0, 160, 120);
      const imgData = tCtx.getImageData(0, 0, 160, 120);
      const data = imgData.data;
      
      let sumX = 0, sumY = 0, count = 0;
      let minX = 160, maxX = 0, minY = 120, maxY = 0;

      // Fast skin pixel scan
      for (let y = 10; y < 110; y += 2) {
        for (let x = 15; x < 145; x += 2) {
          const idx = (y * 160 + x) * 4;
          const r = data[idx], g = data[idx + 1], b = data[idx + 2];
          
          // Normalized skin tone cluster rule
          if (r > 80 && g > 40 && b > 25 && r > g && r > b && (r - g) > 12 && (Math.max(r,g,b) - Math.min(r,g,b)) > 15) {
            sumX += x;
            sumY += y;
            count++;
            if (x < minX) minX = x;
            if (x > maxX) maxX = x;
            if (y < minY) minY = y;
            if (y > maxY) maxY = y;
          }
        }
      }

      if (count > 80) {
        const rawW = Math.max((maxX - minX) / 160 * 1.25, 0.30);
        const rawH = Math.max((maxY - minY) / 120 * 1.35, 0.40);
        const rawCx = (sumX / count) / 160;
        const rawCy = (sumY / count) / 120;
        const rawX = Math.max(0.02, Math.min(0.98 - rawW, rawCx - rawW * 0.5));
        const rawY = Math.max(0.02, Math.min(0.98 - rawH, rawCy - rawH * 0.45));

        // Smooth Exponential Moving Average (alpha = 0.28 for snappy response)
        const alpha = 0.28;
        if (!smoothedFace.init) {
          smoothedFace.x = rawX;
          smoothedFace.y = rawY;
          smoothedFace.w = rawW;
          smoothedFace.h = rawH;
          smoothedFace.init = true;
        } else {
          smoothedFace.x += (rawX - smoothedFace.x) * alpha;
          smoothedFace.y += (rawY - smoothedFace.y) * alpha;
          smoothedFace.w += (rawW - smoothedFace.w) * alpha;
          smoothedFace.h += (rawH - smoothedFace.h) * alpha;
        }
      }

      return smoothedFace;
    }


  // OPTICAL LIP-MOTION TRACKER (RULE 249 PHYSICAL MAR INTERLOCK WITH HYSTERESIS)

  // ANTI-SELF-ECHO MEMORY REGISTRY (RULE 248 & RULE 249)
  let lastXiaomiSpokenPhrases = [];
  let isXiaomiSpeakingAudio = false;
  let xiaomiSpeechFinishedTimestamp = 0;

  function recordXiaomiSpeech(text) {
    if (!text) return;
    const clean = text.replace(/[「」『』*#_~，。！？,.!?]/g, '').trim();
    if (!clean) return;
    // Record full phrase and substrings (tail phrases)
    lastXiaomiSpokenPhrases.push(clean);
    if (clean.length > 4) {
      lastXiaomiSpokenPhrases.push(clean.slice(-6));
      lastXiaomiSpokenPhrases.push(clean.slice(-10));
    }
    // Keep last 15 phrases
    if (lastXiaomiSpokenPhrases.length > 25) {
      lastXiaomiSpokenPhrases = lastXiaomiSpokenPhrases.slice(-25);
    }
  }

  function isEchoOfXiaomi(spokenText) {
    if (!spokenText) return false;
    const cleanSpoken = spokenText.replace(/[「」『』*#_~，。！？,.!?]/g, '').trim();
    if (!cleanSpoken) return false;
    
    // Check if spoken text matches or is contained in recent Xiaomi replies
    for (const phrase of lastXiaomiSpokenPhrases) {
      if (phrase.includes(cleanSpoken) || cleanSpoken.includes(phrase)) {
        return true;
      }
    }
    return false;
  }

  let isPhysicalMouthOpen = false;
  let currentMAR = 0.10;
  let lastMouthOpenTimestamp = 0; // 3-second memory window for natural speech

  function trackMouthAperture(videoEl, mx, my, mw, mh) {
    if (!videoEl.videoWidth || !tCtx) return false;
    const sx = Math.floor((mx / canvas.width) * 160);
    const sy = Math.floor((my / canvas.height) * 120);
    const sw = Math.max(4, Math.floor((mw / canvas.width) * 160));
    const sh = Math.max(4, Math.floor((mh / canvas.height) * 120));
    
    try {
      const imgData = tCtx.getImageData(Math.max(0, sx), Math.max(0, sy), Math.min(160 - sx, sw), Math.min(120 - sy, sh));
      const data = imgData.data;
      let darkPixels = 0, total = 0;
      for (let i = 0; i < data.length; i += 4) {
        const lum = 0.299 * data[i] + 0.587 * data[i+1] + 0.114 * data[i+2];
        if (lum < 65) darkPixels++; // Oral cavity darkness threshold relaxed
        total++;
      }
      const ratio = total > 0 ? (darkPixels / total) : 0;
      currentMAR = 0.08 + ratio * 1.10;
      
      const isOpenNow = (currentMAR > 0.14) || isSpeaking;
      if (isOpenNow) {
        lastMouthOpenTimestamp = Date.now();
      }
      return isOpenNow;
    } catch(e) {
      return false;
    }
  }

  function processVideoLoop(now) {
    if (!isSensorsRunning) return;
    if (canvas.width !== videoEl.videoWidth && videoEl.videoWidth > 0) {
      canvas.width = videoEl.videoWidth;
      canvas.height = videoEl.videoHeight;
    }
    ctx.drawImage(videoEl, 0, 0, canvas.width, canvas.height);

    frameCount++;
    if (now - lastFpsTime >= 1000) {
      currentFps = (frameCount * 1000) / (now - lastFpsTime);
      frameCount = 0;
      lastFpsTime = now;
      document.getElementById('val-fps').textContent = currentFps.toFixed(1) + ' FPS';
    }

    // Optical metrics
    const w = canvas.width;
    const h = canvas.height;
    const imgData = ctx.getImageData(0, 0, w, h);
    const pix = imgData.data;

    let totalLum = 0, sampleCount = 0;
    for (let y = 0; y < h; y += 32) {
      for (let x = 0; x < w; x += 32) {
        const i = (y * w + x) * 4;
        totalLum += 0.299 * pix[i] + 0.587 * pix[i + 1] + 0.114 * pix[i + 2];
        sampleCount++;
      }
    }
    const avgLum = totalLum / sampleCount;
    document.getElementById('val-lux').textContent = (avgLum * 3.8).toFixed(1);
    document.getElementById('val-presence').textContent = avgLum > 15 ? '🎖️ 統帥在席' : '🌑 光線偏暗';

    // Dynamic Target Box & Scale (Rule 249: Follow face movement & distance zoom)
    const track = trackFaceBoundingBox(videoEl, w, h);
    const bx = w * track.x, by = h * track.y, bw = w * track.w, bh = h * track.h;
    ctx.strokeStyle = isSpeaking ? '#F43F5E' : '#00E5FF';
    ctx.lineWidth = 3;
    ctx.strokeRect(bx, by, bw, bh);

    ctx.fillStyle = '#FBBF24';
    ctx.font = 'bold 16px Consolas, monospace';
    ctx.fillText('TARGET: 最高統帥 (霸丸哥) // IN_COMMAND', bx + 10, by - 10);

    // FIVE SENSES BOUNDING BOXES (RULE 249)
    // 眉毛 Eyebrows
    ctx.strokeStyle = '#f43f5e'; ctx.lineWidth = 1.5;
    ctx.strokeRect(bx + bw * 0.12, by + bh * 0.16, bw * 0.32, bh * 0.10);
    ctx.fillStyle = '#f43f5e'; ctx.font = '11px monospace';
    ctx.fillText('眉毛 (Eyebrow)', bx + bw * 0.14, by + bh * 0.14);

    // 眼睛 & 眼鏡 Eyes & Glasses
    ctx.strokeStyle = '#38bdf8';
    ctx.strokeRect(bx + bw * 0.08, by + bh * 0.28, bw * 0.84, bh * 0.18);
    ctx.fillStyle = '#38bdf8';
    ctx.fillText('眼睛 ✕ 眼鏡 (Eyes & Glasses)', bx + bw * 0.10, by + bh * 0.26);

    // 鼻子 Nose
    ctx.strokeStyle = '#f59e0b';
    ctx.strokeRect(bx + bw * 0.36, by + bh * 0.48, bw * 0.28, bh * 0.16);
    ctx.fillStyle = '#f59e0b';
    ctx.fillText('鼻子 (Nose)', bx + bw * 0.38, by + bh * 0.46);

    // 耳朵 Ears
    ctx.strokeStyle = '#f43f5e';
    ctx.strokeRect(bx + bw * 0.90, by + bh * 0.35, bw * 0.16, bh * 0.32);
    ctx.fillStyle = '#f43f5e';
    ctx.fillText('耳朵 (Ear)', bx + bw * 0.90, by + bh * 0.33);

    // 頭髮 Hair
    ctx.strokeStyle = '#94a3b8';
    ctx.strokeRect(bx + bw * 0.05, by - 4, bw * 0.90, bh * 0.14);
    ctx.fillStyle = '#94a3b8';
    ctx.fillText('頭髮 (Hair)', bx + bw * 0.08, by - 8);

    // 嘴巴 (Mouth & Lips) - Lip Sync Gatekeeper (Rule 249)
    const mx = bx + bw * 0.24, my = by + bh * 0.68, mw = bw * 0.52, mh = bh * 0.18;
    isPhysicalMouthOpen = trackMouthAperture(videoEl, mx, my, mw, mh);
    
    ctx.strokeStyle = isPhysicalMouthOpen ? '#f59e0b' : '#10b981';
    ctx.lineWidth = isPhysicalMouthOpen ? 3 : 2;
    ctx.strokeRect(mx, my, mw, isPhysicalMouthOpen ? mh * (1.0 + currentMAR * 1.8) : mh);
    ctx.fillStyle = isPhysicalMouthOpen ? '#f59e0b' : '#10b981';
    const mouthLabel = isPhysicalMouthOpen ? `👄 嘴巴 (張開中 MAR: ${currentMAR.toFixed(2)} -> 解鎖語音)` : `👄 嘴巴 (閉合 MAR: ${currentMAR.toFixed(2)} -> 雜音強制靜音)`;
    ctx.fillText(mouthLabel, mx + 4, my - 6);

    requestAnimationFrame(processVideoLoop);
  }
</script>
</body>
</html>
"""
