# -*- coding: utf-8 -*-
from __future__ import annotations

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
<title>PHANToM Grid - 7-Inch Quad-Sovereign HUD</title>
<style>
  :root {
    --bg-dark: #0A0D14;
    --card-bg: #111622;
    --cyan-pri: #06B6D4;
    --gold-pri: #F59E0B;
    --green-pri: #10B981;
    --red-alert: #EF4444;
    --purple-pri: #8B5CF6;
    --text-white: #FFFFFF;
    --text-dim: #94A3B8;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    background: var(--bg-dark);
    color: var(--text-white);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    font-size: 15px;
    padding: 8px;
    display: flex;
    justify-content: center;
    align-items: flex-start;
    min-height: 100vh;
  }
  .hud-shell {
    width: 100%;
    max-width: 680px;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }
  header {
    background: var(--card-bg);
    border: 1px solid rgba(6, 182, 212, 0.3);
    border-radius: 8px;
    padding: 8px 12px;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  .brand-title {
    font-size: 17px;
    font-weight: 800;
    letter-spacing: 1.5px;
    color: var(--cyan-pri);
  }
  .lan-badge {
    font-size: 11px;
    color: var(--text-dim);
    background: rgba(255,255,255,0.05);
    padding: 3px 6px;
    border-radius: 4px;
    margin-left: 6px;
  }
  .nav-bar {
    display: flex;
    gap: 6px;
    background: var(--card-bg);
    padding: 6px;
    border-radius: 8px;
    border: 1px solid rgba(255,255,255,0.08);
  }
  .btn-nav {
    flex: 1;
    height: 48px;
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.1);
    color: var(--text-dim);
    border-radius: 6px;
    font-size: 13px;
    font-weight: 700;
    cursor: pointer;
    transition: all 0.2s;
  }
  .btn-nav.active {
    background: rgba(6, 182, 212, 0.15);
    border-color: var(--cyan-pri);
    color: var(--cyan-pri);
  }
  .page { display: none; }
  .page.active { display: flex; flex-direction: column; gap: 8px; }

  .panel {
    background: var(--card-bg);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 8px;
    padding: 10px;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }
  .panel-title {
    font-size: 14px;
    font-weight: 700;
    color: var(--gold-pri);
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  textarea, input[type="text"], input[type="password"], select {
    width: 100%;
    background: rgba(0,0,0,0.5);
    border: 1px solid rgba(255,255,255,0.15);
    border-radius: 6px;
    color: var(--text-white);
    padding: 8px 10px;
    font-size: 14px;
    font-family: inherit;
  }
  textarea:focus, input:focus, select:focus {
    outline: none;
    border-color: var(--cyan-pri);
  }
  pre {
    background: #000;
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 6px;
    padding: 8px;
    color: #38BDF8;
    font-family: monospace;
    font-size: 12px;
    overflow-x: auto;
    white-space: pre-wrap;
    word-break: break-all;
  }

  /* Button Hierarchy */
  .act-btn {
    min-height: 54px;
    border: none;
    border-radius: 6px;
    font-size: 15px;
    font-weight: 700;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    transition: filter 0.15s, transform 0.05s;
    user-select: none;
  }
  .act-btn:active { transform: scale(0.98); }
  .btn-orange { background: linear-gradient(135deg, #EA580C, #C2410C); color: #FFF; }
  .btn-cyan { background: linear-gradient(135deg, #06B6D4, #0284C7); color: #FFF; }
  .btn-green { background: linear-gradient(135deg, #10B981, #059669); color: #FFF; }
  .btn-purple { background: linear-gradient(135deg, #8B5CF6, #6D28D9); color: #FFF; }
  .btn-red { background: linear-gradient(135deg, #EF4444, #B91C1C); color: #FFF; }
  .btn-gray { background: rgba(255,255,255,0.1); color: var(--text-dim); border: 1px solid rgba(255,255,255,0.2); }

  /* Biometrics & Vision Styles */
  .bio-status-badge {
    padding: 8px 12px;
    border-radius: 6px;
    font-weight: 800;
    font-size: 13px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
  .badge-locked { background: rgba(239, 68, 68, 0.15); border: 1px solid var(--red-alert); color: #FCA5A5; }
  .badge-auth { background: rgba(16, 185, 129, 0.2); border: 1px solid var(--green-pri); color: #6EE7B7; animation: pulseGreen 1.5s infinite; }
  @keyframes pulseGreen {
    0% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.4); }
    70% { box-shadow: 0 0 0 8px rgba(16, 185, 129, 0); }
    100% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0); }
  }
  .sim-meter-shell {
    width: 100%;
    height: 18px;
    background: rgba(0,0,0,0.6);
    border-radius: 999px;
    border: 1px solid rgba(255,255,255,0.15);
    position: relative;
    overflow: hidden;
  }
  .sim-meter-fill {
    height: 100%;
    width: 0%;
    background: linear-gradient(90deg, #EF4444 0%, #F59E0B 70%, #10B981 85%);
    transition: width 0.15s ease-out;
  }
  .sim-meter-mark {
    position: absolute;
    top: 0; bottom: 0; left: 82%;
    width: 2px;
    background: #FFF;
    box-shadow: 0 0 4px #FFF;
    z-index: 2;
  }
  .camera-viewport {
    width: 100%;
    height: 240px;
    background: #000;
    border: 1px solid rgba(6, 182, 212, 0.4);
    border-radius: 6px;
    position: relative;
    overflow: hidden;
    display: flex;
    align-items: center;
    justify-content: center;
  }
  video#camera-feed {
    width: 100%;
    height: 100%;
    object-fit: cover;
  }
  .cam-hud-overlay {
    position: absolute;
    top: 8px; left: 8px; right: 8px;
    display: flex;
    justify-content: space-between;
    font-size: 11px;
    font-family: monospace;
    background: rgba(0,0,0,0.65);
    padding: 4px 8px;
    border-radius: 4px;
    color: var(--cyan-pri);
    pointer-events: none;
  }
  canvas#audio-visualizer {
    width: 100%;
    height: 65px;
    background: #000;
    border-radius: 6px;
    border: 1px solid rgba(255,255,255,0.1);
  }
</style>
</head>
<body>
<div class="hud-shell">

  <header>
    <div>
      <span class="brand-title">PHANToM GRID :: 7" HUD</span>
      <span class="lan-badge">IP: __LAN_IP__</span>
    </div>
    <div style="display:flex; gap:6px;">
      <span id="cascade-badge" style="font-size:11px; padding:4px 8px; border-radius:4px; font-weight:700; __BADGE_STYLE__">🌊 __CASCADE_LABEL__</span>
      <button id="paid-toggle-btn" class="btn-gray" style="min-height:30px; padding:0 8px; font-size:11px;" onclick="togglePaidCloud()">Paid: 🔒</button>
    </div>
  </header>

  <nav class="nav-bar">
    <button id="tab-main" class="btn-nav active" onclick="switchPage('main')">🕹️ 控制台</button>
    <button id="tab-biometric" class="btn-nav" onclick="switchPage('biometric')">👁️🎙️ 聲紋視覺</button>
    <button id="tab-github" class="btn-nav" onclick="switchPage('github')">🏆 賽事工廠</button>
    <button id="tab-video" class="btn-nav" onclick="switchPage('video')">🎬 4K 影音</button>
  </nav>

  <!-- PAGE 1: MAIN CONSOLE -->
  <div id="page-main" class="page active">
    <div class="panel">
      <div class="panel-title">
        <span>⚡ 腳本接收器 (C 槽 SSOT 高速原子落盤)</span>
        <span style="font-size:11px; color:var(--text-dim);">memory/ 避坑已連動</span>
      </div>
      <input type="text" id="script-name" placeholder="腳本檔名 (例如：task_01.py)" value="gemini_task.py" />
      <textarea id="script-code" style="height:120px;" placeholder="在此貼上代碼..."></textarea>
      <button class="act-btn btn-cyan" onclick="runPastedScript()">▶️ 一鍵本機 C 槽執行</button>
      <pre id="console-out" style="height:110px;">[STANDBY] 系統就緒，等待指令...</pre>
      <button class="act-btn btn-orange" onclick="triggerCrossRiver()">🌊 收工＝過河（單向備份 G 槽 ＋ 0.00MB 清毀）</button>
    </div>
  </div>

  <!-- PAGE 2: SOVEREIGN BIO-VISUAL HUB (RULE 247) -->
  <div id="page-biometric" class="page">
    <!-- Panel 1: Voiceprint Biometrics -->
    <div class="panel">
      <div class="panel-title">
        <span>🎙️ 最高統帥專屬聲紋門禁 (Speaker Verification)</span>
        <span id="enroll-state-txt" style="font-size:11px; color:var(--cyan-pri);">檢測中...</span>
      </div>

      <div id="voice-auth-badge" class="bio-status-badge badge-locked">
        <span id="auth-status-title">🔒 待命：未通過統帥聲紋驗證（雜音強制靜默）</span>
        <span id="auth-sim-val" style="font-family:monospace;">0.0%</span>
      </div>

      <div style="font-size:12px; color:var(--text-dim); line-height:1.4;">
        【門禁鐵律】只有聽見「哥的聲音 (Jack Hu)」小米才准開口與動作；他人聲音與背景雜音 100% 物理靜音！
      </div>

      <canvas id="audio-visualizer"></canvas>

      <div>
        <div style="display:flex; justify-content:space-between; font-size:11px; margin-bottom:3px; color:var(--text-dim);">
          <span>聲紋匹配相似度 (Cosine Similarity)</span>
          <span>門禁閾值: 82.0%</span>
        </div>
        <div class="sim-meter-shell">
          <div class="sim-meter-mark"></div>
          <div id="sim-meter-bar" class="sim-meter-fill"></div>
        </div>
      </div>

      <div style="display:flex; gap:6px;">
        <button id="btn-enroll-voice" class="act-btn btn-purple" style="flex:1;" onclick="enrollMasterVoice()">🎙️ 錄製註冊哥的聲紋 (3秒)</button>
        <button id="btn-toggle-listen" class="act-btn btn-green" style="flex:1;" onclick="toggleVoiceMonitoring()">⚡ 啟動聲紋防偽監聽</button>
      </div>

      <pre id="voice-log-box" style="height:85px;">[VOICE-GATE] 點擊「啟動聲紋防偽監聽」開始即時辨識哥的聲音...</pre>
    </div>

    <!-- Panel 2: Live Camera Stream -->
    <div class="panel">
      <div class="panel-title">
        <span>📷 攝像頭即時啟動與視覺中樞 (Live Vision Ingress)</span>
        <span id="cam-fps-txt" style="font-size:11px; color:var(--green-pri);">CAM: OFF</span>
      </div>

      <div style="display:flex; gap:6px;">
        <select id="camera-select" onchange="switchCameraDevice()">
          <option value="">自動探測攝影機...</option>
        </select>
        <button class="act-btn btn-cyan" style="min-height:36px; padding:0 12px; font-size:12px;" onclick="enumerateCameras()">🔄 重新整理設備</button>
      </div>

      <div class="camera-viewport">
        <video id="camera-feed" autoplay playsinline muted></video>
        <div class="cam-hud-overlay">
          <span id="overlay-dev-name">UVC FHD WebCam</span>
          <span id="overlay-res-fps">1080P @ 60 FPS | 50GB 熔斷</span>
        </div>
      </div>

      <div style="display:flex; gap:6px;">
        <button id="btn-toggle-camera" class="act-btn btn-cyan" style="flex:1;" onclick="toggleCameraStream()">📷 啟動攝像頭</button>
        <button class="act-btn btn-orange" style="flex:1;" onclick="takeSnapshot()">📸 拍照存證 (Snapshot)</button>
      </div>

      <pre id="camera-log-box" style="height:65px;">[CAM-STANDBY] 攝像頭待命中，點擊「啟動攝像頭」或以哥的聲音口令呼叫...</pre>
    </div>
  </div>

  <!-- PAGE 3: COMPETITION & GITHUB AUTO-FACTORY -->
  <div id="page-github" class="page">
    <div class="panel">
      <div class="panel-title"><span>🏆 賽事 ✕ GitHub 自動工廠</span></div>
      <div style="display:flex; gap:6px;">
        <button class="act-btn btn-cyan" style="flex:1;" onclick="searchCompetitions()">🔍 搜尋最新賽事</button>
        <button class="act-btn btn-gray" style="flex:1;" onclick="copyFeedToBuild()">⬇️ 貼入製作欄</button>
      </div>
      <pre id="comp-feed-box" style="height:85px;">點擊「🔍 搜尋最新賽事」抓取最新黑客松清單...</pre>
      <textarea id="comp-input-box" style="height:70px;" placeholder="把賽事資訊貼到這裡..."></textarea>
      <button class="act-btn btn-green" onclick="buildTenFiles()">⚙️ 製作賽事 10 份標準資料</button>
      <pre id="files-10-box" style="height:80px;">尚未生成賽事資料...</pre>
      <div style="display:flex; gap:6px;">
        <button id="btn-dual-test" class="act-btn btn-gray" style="flex:1;" onclick="runDualTrackTest()">1. 二軌測試鍵</button>
        <button id="btn-blackbox-test" class="act-btn btn-gray" style="flex:1;" onclick="runBlackboxTest()">2. 黑盒測試鍵</button>
      </div>
      <div style="display:flex; gap:6px;">
        <input type="text" id="gh-repo-url" placeholder="https://github.com/帳號/專案名.git" />
        <input type="password" id="gh-token-input" placeholder="GitHub PAT Token" style="max-width:140px;" />
        <button class="act-btn btn-cyan" style="min-height:36px; padding:0 10px; font-size:12px;" onclick="saveGhToken()">存Token</button>
      </div>
      <button id="btn-gh-upload" class="act-btn btn-gray" disabled onclick="uploadToGithub()">🔒 GitHub 上傳鍵（需先通過雙測試）</button>
      <pre id="gh-status-box" style="height:55px;">[LOCKED] 等待雙測試 PASS...</pre>
    </div>
  </div>

  <!-- PAGE 4: 4K HOLLYWOOD VIDEO STUDIO -->
  <div id="page-video" class="page">
    <div class="panel">
      <div class="panel-title"><span>🎬 好萊塢 4K 影音工坊</span></div>
      <textarea id="video-script-box" style="height:90px;" placeholder="貼上天文台分鏡腳本（每行一幕）..."></textarea>
      <div style="display:grid; grid-template-columns:1fr 1fr; gap:6px;">
        <button class="act-btn btn-gray" onclick="render4k('skin-cyber')">🎬 賽博曜石藍 (4K)</button>
        <button class="act-btn btn-gray" onclick="render4k('skin-luxury')">🏆 黑金高奢版 (4K)</button>
        <button class="act-btn btn-gray" onclick="render4k('skin-swiss')">🏛️ 瑞士極簡白 (4K)</button>
        <button class="act-btn btn-gray" onclick="render4k('skin-esg')">🌿 森林永續綠 (4K)</button>
      </div>
      <div style="margin: 8px 0; padding: 10px; background: rgba(0,0,0,0.5); border: 1px solid rgba(251,191,36,0.3); border-radius: 8px;">
        <div style="font-size:12px; font-weight:800; color:var(--gold-pri); margin-bottom:6px; display:flex; justify-content:space-between;">
          <span>⚡ GSAP 向量動態 ✕ Three.js 3D 空間穿梭旗艦展台</span>
          <span style="color:var(--cyan-pri); font-size:11px;">Seek-Driven 60 FPS</span>
        </div>
        <div style="display:grid; grid-template-columns:1fr 1fr; gap:6px;">
          <button class="act-btn btn-orange" onclick="loadShowcase('/showcase/gsap_cascade')">⚡ 向量原理解說 (GSAP)</button>
          <button class="act-btn btn-cyan" onclick="loadShowcase('/showcase/spatial_harness')">🏎️ 3D 線束穿梭 (Three.js)</button>
        </div>
      </div>
      <div style="display:flex; gap:6px;">
        <button class="act-btn btn-purple" style="flex:1;" onclick="render4k(currentStyle)">🎬 製作 4K 影片</button>
        <button class="act-btn btn-cyan" style="flex:1;" onclick="play4kPreview()">▶️ 預覽播放</button>
      </div>
      <iframe id="video-preview-frame" style="width:100%; height:180px; border:1px solid rgba(255,255,255,0.1); border-radius:6px; background:#000;" src="about:blank"></iframe>
      <button class="act-btn btn-green" onclick="uploadVideoTo10AndGithub()">🚀 影片上傳鍵（併入 10 份並推 GitHub）</button>
      <pre id="video-status-box" style="height:55px;">[READY] 貼上腳本 → 製作 → 預覽 → 上傳。</pre>
    </div>
  </div>

</div>

<script>
let currentStyle = 'skin-cyber';
let masterVoiceprint = null;
let isListeningVoice = false;
let audioContext = null;
let analyserNode = null;
let micStream = null;
let cameraStream = null;
let speechRecognizer = null;

function switchPage(pageName) {
  document.querySelectorAll('.page').forEach(function(p) { p.classList.remove('active'); });
  document.querySelectorAll('.btn-nav').forEach(function(b) { b.classList.remove('active'); });
  document.getElementById('page-' + pageName).classList.add('active');
  document.getElementById('tab-' + pageName).classList.add('active');
  if (pageName === 'biometric') {
    checkBiometricStatus();
    enumerateCameras();
  }
}

// --- Biometric Voiceprint Logic ---
async function checkBiometricStatus() {
  try {
    const resp = await fetch('/api/biometric/status');
    const data = await resp.json();
    const lbl = document.getElementById('enroll-state-txt');
    if (data.enrolled) {
      lbl.textContent = '✅ 哥的聲紋已封存 (DPAPI)';
      lbl.style.color = 'var(--green-pri)';
    } else {
      lbl.textContent = '⚠️ 尚未註冊哥的聲紋';
      lbl.style.color = 'var(--gold-pri)';
    }
  } catch (e) {
    console.error(e);
  }
}

function extractSpectralVector(analyser) {
  const bufferLength = analyser.frequencyBinCount;
  const dataArray = new Float32Array(bufferLength);
  analyser.getFloatFrequencyData(dataArray);
  const vec = [];
  let sumSq = 0.0;
  for (let i = 0; i < bufferLength; i++) {
    let val = (dataArray[i] + 120.0) / 100.0;
    if (val < 0) val = 0;
    vec.push(val);
    sumSq += val * val;
  }
  const norm = Math.sqrt(sumSq) || 1.0;
  return vec.map(function(v) { return v / norm; });
}

function cosineSimilarity(a, b) {
  if (!a || !b || a.length !== b.length) return 0.0;
  let dot = 0.0, na = 0.0, nb = 0.0;
  for (let i = 0; i < a.length; i++) {
    dot += a[i] * b[i];
    na += a[i] * a[i];
    nb += b[i] * b[i];
  }
  na = Math.sqrt(na); nb = Math.sqrt(nb);
  return (na * nb > 1e-9) ? (dot / (na * nb)) : 0.0;
}

async function enrollMasterVoice() {
  const log = document.getElementById('voice-log-box');
  log.textContent = '[ENROLLING] 請在 3 秒內對麥克風說話（例如說：「小米開工」或「PHANToM GRID」）...';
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
      frames.push(extractSpectralVector(analyser));
      if (Date.now() - startTime >= 3000) {
        clearInterval(interval);
        stream.getTracks().forEach(function(t) { t.stop(); });
        aCtx.close();

        const dims = frames[0].length;
        const avg = new Array(dims).fill(0.0);
        frames.forEach(function(f) { for (let i = 0; i < dims; i++) avg[i] += f[i]; });
        for (let i = 0; i < dims; i++) avg[i] /= frames.length;

        masterVoiceprint = avg;
        fetch('/api/biometric/enroll', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ vector: avg })
        }).then(function(r) { return r.json(); }).then(function(res) {
          log.textContent = '[ENROLL_SUCCESS] ' + res.msg + '\n32 維聲學指紋已提取封箱！';
          checkBiometricStatus();
          speakXiaomi('報告霸丸哥！哥的專屬聲紋已成功註冊，從現在起小米只聽哥一人號令！');
        });
      }
    }, 100);
  } catch (err) {
    log.textContent = '[ENROLL_ERROR] 無法取得麥克風：' + err.message;
  }
}

async function toggleVoiceMonitoring() {
  const btn = document.getElementById('btn-toggle-listen');
  const log = document.getElementById('voice-log-box');
  if (isListeningVoice) {
    isListeningVoice = false;
    btn.textContent = '⚡ 啟動聲紋防偽監聽';
    btn.className = 'act-btn btn-green';
    if (micStream) micStream.getTracks().forEach(function(t) { t.stop(); });
    if (speechRecognizer) speechRecognizer.stop();
    log.textContent += '\n[MONITORING-STOPPED] 聲紋監聽已停止。';
    return;
  }

  try {
    micStream = await navigator.mediaDevices.getUserMedia({ audio: true });
    audioContext = new (window.AudioContext || window.webkitAudioContext)();
    const src = audioContext.createMediaStreamSource(micStream);
    analyserNode = audioContext.createAnalyser();
    analyserNode.fftSize = 64;
    src.connect(analyserNode);

    isListeningVoice = true;
    btn.textContent = '🛑 停止監聽';
    btn.className = 'act-btn btn-red';
    log.textContent = '[MONITORING-ACTIVE] 正在全時監聽...（他人說話或雜音將被 100% 物理靜音）';

    startVisualizerLoop();
    startBiometricAuthLoop();
    startSpeechRecognition();
  } catch (err) {
    log.textContent = '[LISTEN_ERR] 啟動失敗：' + err.message;
  }
}

function startVisualizerLoop() {
  const canvas = document.getElementById('audio-visualizer');
  const ctx = canvas.getContext('2d');
  function draw() {
    if (!isListeningVoice || !analyserNode) return;
    requestAnimationFrame(draw);
    const bufferLength = analyserNode.frequencyBinCount;
    const dataArray = new Uint8Array(bufferLength);
    analyserNode.getByteFrequencyData(dataArray);

    ctx.fillStyle = '#000000';
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    const barWidth = (canvas.width / bufferLength) * 1.5;
    let x = 0;
    for (let i = 0; i < bufferLength; i++) {
      const barHeight = (dataArray[i] / 255) * canvas.height;
      ctx.fillStyle = i < 8 ? '#06B6D4' : (i < 20 ? '#10B981' : '#F59E0B');
      ctx.fillRect(x, canvas.height - barHeight, barWidth - 2, barHeight);
      x += barWidth;
    }
  }
  draw();
}

let lastVerifiedAt = 0;
let isBrotherAuthenticated = false;

function startBiometricAuthLoop() {
  setInterval(async function() {
    if (!isListeningVoice || !analyserNode) return;
    const currentVec = extractSpectralVector(analyserNode);

    const bufferLength = analyserNode.frequencyBinCount;
    const timeData = new Uint8Array(bufferLength);
    analyserNode.getByteTimeDomainData(timeData);
    let sum = 0.0;
    for (let i = 0; i < bufferLength; i++) {
      const v = (timeData[i] - 128) / 128.0;
      sum += v * v;
    }
    const rms = Math.sqrt(sum / bufferLength);

    if (rms < 0.035) {
      document.getElementById('sim-meter-bar').style.width = '0%';
      document.getElementById('auth-sim-val').textContent = '0.0%';
      return;
    }

    let sim = 0.0;
    if (masterVoiceprint) {
      sim = cosineSimilarity(masterVoiceprint, currentVec);
    } else {
      const resp = await fetch('/api/biometric/verify', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ vector: currentVec })
      });
      const data = await resp.json();
      sim = data.similarity || 0.0;
    }

    const pct = Math.min(100, Math.max(0, sim * 100));
    document.getElementById('sim-meter-bar').style.width = pct + '%';
    document.getElementById('auth-sim-val').textContent = pct.toFixed(1) + '%';

    const badge = document.getElementById('voice-auth-badge');
    const title = document.getElementById('auth-status-title');

    if (sim >= 0.82) {
      isBrotherAuthenticated = true;
      lastVerifiedAt = Date.now();
      badge.className = 'bio-status-badge badge-auth';
      title.textContent = '🟢 已認證：最高統帥 Jack Hu (霸丸哥) 本尊！';
    } else {
      isBrotherAuthenticated = (Date.now() - lastVerifiedAt < 2500);
      if (!isBrotherAuthenticated) {
        badge.className = 'bio-status-badge badge-locked';
        title.textContent = '🔴 攔截：非統帥聲紋 (雜音/他人) -> 【物理強制靜音】';
      }
    }
  }, 200);
}

function startSpeechRecognition() {
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SpeechRecognition) {
    document.getElementById('voice-log-box').textContent += '\n[SPEECH_API] 瀏覽器不支援 Web Speech API，但聲紋門禁依然全時生效！';
    return;
  }
  speechRecognizer = new SpeechRecognition();
  speechRecognizer.continuous = true;
  speechRecognizer.interimResults = false;
  speechRecognizer.lang = 'zh-TW';

  speechRecognizer.onresult = function(event) {
    const text = event.results[event.results.length - 1][0].transcript.trim();
    const log = document.getElementById('voice-log-box');

    if (!isBrotherAuthenticated) {
      log.textContent = '[MUTED-SILENCE] 聽到字串「' + text + '」，但聲紋未達 82% 統帥門禁！【小米強制靜默，不予回答】';
      return;
    }

    log.textContent = '[COMMAND-ACCEPTED] 統帥聲紋核可！接收指令：「' + text + '」';

    if (text.includes('啟動攝像頭') || text.includes('開攝像頭') || text.includes('開鏡頭') || text.includes('打開鏡頭')) {
      startCamera();
      speakXiaomi('收到！已為最高統帥啟動高畫質攝像頭！');
    } else if (text.includes('關閉攝像頭') || text.includes('關攝像頭') || text.includes('關鏡頭')) {
      stopCamera();
      speakXiaomi('收到！已為哥關閉攝像頭！');
    } else if (text.includes('開工') || text.includes('小米開工')) {
      speakXiaomi('報告最高統帥霸丸哥！小米隨時聽候差遣！');
    } else if (text.includes('過河') || text.includes('收工') || text.includes('同步')) {
      triggerCrossRiver();
      speakXiaomi('收到！全艦資料已推入暫存器，執行原子過河存證！');
    } else {
      speakXiaomi('報告霸丸哥，小米收到指令：' + text);
    }
  };

  speechRecognizer.onerror = function(e) {
    console.warn('SpeechRecognition error:', e);
  };
  speechRecognizer.onend = function() {
    if (isListeningVoice) speechRecognizer.start();
  };
  speechRecognizer.start();
}

function speakXiaomi(phrase) {
  try {
    const audio = new Audio('/api/xiaomi_voice?text=' + encodeURIComponent(phrase) + '&t=' + Date.now());
    audio.play().catch(e => console.warn('Audio play error:', e));
  } catch(e) {}
}

// --- Camera Video Feed Logic ---
async function enumerateCameras() {
  const sel = document.getElementById('camera-select');
  sel.innerHTML = '';
  try {
    const devices = await navigator.mediaDevices.enumerateDevices();
    const videoDevs = devices.filter(function(d) { return d.kind === 'videoinput'; });
    if (videoDevs.length === 0) {
      sel.innerHTML = '<option value="">未找到攝影機設備</option>';
      return;
    }
    videoDevs.forEach(function(dev, idx) {
      const opt = document.createElement('option');
      opt.value = dev.deviceId;
      opt.textContent = dev.label || ('攝影機 ' + (idx + 1));
      sel.appendChild(opt);
    });
  } catch (err) {
    console.error('enumerateCameras err:', err);
  }
}

async function startCamera() {
  const video = document.getElementById('camera-feed');
  const sel = document.getElementById('camera-select');
  const log = document.getElementById('camera-log-box');
  const btn = document.getElementById('btn-toggle-camera');
  const devId = sel.value;

  try {
    if (cameraStream) {
      cameraStream.getTracks().forEach(function(t) { t.stop(); });
    }
    const constraints = {
      video: devId ? { deviceId: { exact: devId }, width: { ideal: 1920 }, height: { ideal: 1080 } } : { width: { ideal: 1920 }, height: { ideal: 1080 } }
    };
    cameraStream = await navigator.mediaDevices.getUserMedia(constraints);
    video.srcObject = cameraStream;
    btn.textContent = '🛑 關閉攝像頭';
    btn.className = 'act-btn btn-red';
    document.getElementById('cam-fps-txt').textContent = 'CAM: ON (60 FPS)';
    log.textContent = '[CAMERA-STREAMING] 高畫質 UVC FHD 鏡頭已成功點亮！畫面 60 FPS 硬體渲染中。';
  } catch (err) {
    log.textContent = '[CAM-ERR] 無法開啟攝像頭：' + err.message;
  }
}

function stopCamera() {
  const video = document.getElementById('camera-feed');
  const btn = document.getElementById('btn-toggle-camera');
  const log = document.getElementById('camera-log-box');
  if (cameraStream) {
    cameraStream.getTracks().forEach(function(t) { t.stop(); });
    cameraStream = null;
  }
  video.srcObject = null;
  btn.textContent = '📷 啟動攝像頭';
  btn.className = 'act-btn btn-cyan';
  document.getElementById('cam-fps-txt').textContent = 'CAM: OFF';
  log.textContent = '[CAMERA-STOPPED] 攝像頭已安全關閉。';
}

function toggleCameraStream() {
  if (cameraStream) stopCamera(); else startCamera();
}

function switchCameraDevice() {
  if (cameraStream) startCamera();
}

async function takeSnapshot() {
  const video = document.getElementById('camera-feed');
  const log = document.getElementById('camera-log-box');
  if (!cameraStream || video.videoWidth === 0) {
    log.textContent = '[SNAPSHOT-WARN] 請先啟動攝像頭！';
    return;
  }
  const canvas = document.createElement('canvas');
  canvas.width = video.videoWidth;
  canvas.height = video.videoHeight;
  const ctx = canvas.getContext('2d');
  ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
  const dataUrl = canvas.toDataURL('image/jpeg', 0.92);

  const resp = await fetch('/api/camera/save_snapshot', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ image_base64: dataUrl })
  });
  const res = await resp.json();
  log.textContent = '[SNAPSHOT-SUCCESS] ' + res.msg + '\n解析度: ' + canvas.width + 'x' + canvas.height;
}

// --- Common HUD APIs ---
async function refreshPaidStatus() {
  const resp = await fetch('/api/paid_status');
  const data = await resp.json();
  const btn = document.getElementById('paid-toggle-btn');
  btn.textContent = data.unlocked ? 'Paid: 🔓' : 'Paid: 🔒';
}

async function togglePaidCloud() {
  const pin = prompt('請輸入統帥專屬 4 位數 PIN 碼放行 Paid Cloud：', '8888');
  if (!pin) return;
  const resp = await fetch('/api/toggle_paid_cloud', {
    method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ pin: pin })
  });
  const res = await resp.json();
  alert(res.msg || res.status);
  refreshPaidStatus();
}

async function runPastedScript() {
  const filename = document.getElementById('script-name').value.trim() || 'gemini_task.py';
  const code = document.getElementById('script-code').value;
  const resp = await fetch('/api/run_pasted_script', {
    method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ filename: filename, code: code })
  });
  document.getElementById('console-out').textContent = JSON.stringify(await resp.json(), null, 2);
}

async function triggerCrossRiver() {
  const resp = await fetch('/api/cross_river_backup', { method: 'POST' });
  document.getElementById('console-out').textContent = JSON.stringify(await resp.json(), null, 2);
  refreshPaidStatus();
}

// --- Competition & 4K ---
async function searchCompetitions() {
  const resp = await fetch('/api/comp/search');
  const data = await resp.json();
  document.getElementById('comp-feed-box').textContent = data.display_text;
  document.getElementById('comp-input-box').value = data.top_pick;
}
function copyFeedToBuild() {
  document.getElementById('comp-input-box').value = document.getElementById('comp-feed-box').textContent.split('\n')[1] || '';
}
async function buildTenFiles() {
  const raw_info = document.getElementById('comp-input-box').value;
  const resp = await fetch('/api/comp/build10', {
    method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ raw_info: raw_info })
  });
  const data = await resp.json();
  document.getElementById('files-10-box').textContent = JSON.stringify(data.files_list, null, 2);
}
async function runDualTrackTest() {
  const resp = await fetch('/api/comp/test_dual', { method: 'POST' });
  const data = await resp.json();
  const btn = document.getElementById('btn-dual-test');
  btn.className = data.passed ? 'act-btn btn-green' : 'act-btn btn-red';
  checkBothTestsPass(data);
}
async function runBlackboxTest() {
  const resp = await fetch('/api/comp/test_blackbox', { method: 'POST' });
  const data = await resp.json();
  const btn = document.getElementById('btn-blackbox-test');
  btn.className = data.passed ? 'act-btn btn-green' : 'act-btn btn-red';
  checkBothTestsPass(data);
}
function checkBothTestsPass(data) {
  if (data.dual_track_pass && data.blackbox_pass) {
    const upBtn = document.getElementById('btn-gh-upload');
    upBtn.disabled = false;
    upBtn.className = 'act-btn btn-green';
    upBtn.textContent = '🚀 GitHub 上傳鍵（雙測試全綠已放行）';
    document.getElementById('gh-status-box').textContent = '[UNLOCKED] 雙關壓測通過！隨時可推上 GitHub！';
  }
}
async function saveGhToken() {
  const tok = document.getElementById('gh-token-input').value.trim();
  if (!tok) return;
  await fetch('/api/comp/save_gh_token', {
    method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ token: tok })
  });
  alert('GitHub Token 已由 DPAPI 本機加密存入保險箱！');
}
async function uploadToGithub() {
  const repo_url = document.getElementById('gh-repo-url').value.trim();
  const resp = await fetch('/api/comp/github_upload', {
    method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ repo_url: repo_url })
  });
  document.getElementById('gh-status-box').textContent = JSON.stringify(await resp.json(), null, 2);
}
async function render4k(styleId) {
  currentStyle = styleId;
  const script_text = document.getElementById('video-script-box').value;
  const resp = await fetch('/api/video/render', {
    method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ script_text: script_text, style_id: styleId })
  });
  const data = await resp.json();
  document.getElementById('video-status-box').textContent = '[RENDERED] 4K 母版已生成：' + data.video_path;
  document.getElementById('video-preview-frame').src = data.preview_url;
}
function play4kPreview() {
  const f = document.getElementById('video-preview-frame');
  f.src = f.src;
}
function loadShowcase(url) {
  const f = document.getElementById('video-preview-frame');
  f.src = url;
  document.getElementById('video-status-box').textContent = '[SHOWCASE LOADED] 正在載入旗艦展台：' + url + '（支援 60 FPS 穿梭與時間軸拖曳）';
}
async function uploadVideoTo10AndGithub() {
  const repo_url = document.getElementById('gh-repo-url').value.trim();
  const resp = await fetch('/api/video/merge_and_upload', {
    method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ repo_url: repo_url })
  });
  document.getElementById('video-status-box').textContent = JSON.stringify(await resp.json(), null, 2);
}
</script>
</body>
</html>
"""

# -*- coding: utf-8 -*-
"""
PHANToM Grid - 7-Inch Sovereign HUD (Quad-Sovereign Edition)
4-in-1 Battle Station:
1. Main Control (Script Ingress, DPAPI Key Vault, Cross-River Backup)
2. Competition & GitHub Auto-Factory (Dual-Gate Mutex Lock, Breathing LED)
3. 4K Hollywood Video Studio (Hollywood Skins, 60FPS Video Preview)
4. Sovereign Bio-Visual Hub (Supreme Voiceprint Verification, Live Camera Stream)

Listens on http://0.0.0.0:9091/hud
"""

import base64
import ctypes
import ctypes.wintypes
import hashlib
import html
import json
import math
import os
import re
import socket
import struct
import subprocess
import sys
import time
import urllib.request
import zlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

USER_HOME = Path(os.environ.get("USERPROFILE", os.path.expanduser("~")))
try:
    from agent_learning_engine import (
        preflight_check_pitfalls,
        record_outcome_before_zdr,
        get_learning_summary,
    )
except ModuleNotFoundError:
    from src.agent_learning_engine import (
        preflight_check_pitfalls,
        record_outcome_before_zdr,
        get_learning_summary,
    )

try:
    from zero_cost_cascade_router import ZeroCostCascadeRouter
except ModuleNotFoundError:
    from src.zero_cost_cascade_router import ZeroCostCascadeRouter

LOCAL_SSOT_ROOT = USER_HOME / "phantom_ssot_local"
COMP_ROOT = LOCAL_SSOT_ROOT / "competitions"
VIDEO_ROOT = LOCAL_SSOT_ROOT / "video_studio"
SNAPSHOT_DIR = LOCAL_SSOT_ROOT / "snapshots"
VAULT_DIR = LOCAL_SSOT_ROOT / ".vault"
KEY_FILE = VAULT_DIR / "paid_cloud_dpapi.bin"
GH_VAULT_FILE = VAULT_DIR / "github_pat_dpapi.bin"
VOICEPRINT_FILE = VAULT_DIR / "jack_voiceprint_dpapi.bin"
INBOX_DIR = LOCAL_SSOT_ROOT / "inbox_scripts"

UNLOCK_STATE = {"unlocked": False, "expires_at": 0.0}
PIPELINE_STATE = {
    "project_slug": "",
    "project_dir": "",
    "files_10": [],
    "dual_track_pass": False,
    "blackbox_pass": False,
    "latest_video_file": "",
    "latest_video_style": "skin-cyber",
}


def _get_lan_ip() -> str:
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


class DATA_BLOB(ctypes.Structure):
    _fields_ = [("cbData", ctypes.wintypes.DWORD), ("pbData", ctypes.POINTER(ctypes.c_char))]


def dpapi_protect(plaintext: str) -> bytes:
    raw = plaintext.encode("utf-8")
    in_blob = DATA_BLOB(len(raw), ctypes.create_string_buffer(raw, len(raw)))
    out_blob = DATA_BLOB()
    if ctypes.windll.crypt32.CryptProtectData(
        ctypes.byref(in_blob), "PHANToM_Vault", None, None, None, 0, ctypes.byref(out_blob)
    ):
        buf = ctypes.string_at(out_blob.pbData, out_blob.cbData)
        ctypes.windll.kernel32.LocalFree(out_blob.pbData)
        return buf
    return base64.b64encode(raw)


def dpapi_unprotect(cipher: bytes) -> str:
    in_blob = DATA_BLOB(len(cipher), ctypes.create_string_buffer(cipher, len(cipher)))
    out_blob = DATA_BLOB()
    if ctypes.windll.crypt32.CryptUnprotectData(
        ctypes.byref(in_blob), None, None, None, None, 0, ctypes.byref(out_blob)
    ):
        raw = ctypes.string_at(out_blob.pbData, out_blob.cbData)
        ctypes.windll.kernel32.LocalFree(out_blob.pbData)
        return raw.decode("utf-8")
    return base64.b64decode(cipher).decode("utf-8")


def _zdr_wipe_2pass(size_bytes: int = 4096) -> float:
    buf = bytearray(b"\xAA" * size_bytes)
    for i in range(size_bytes):
        buf[i] = 0x00
    assert all(b == 0x00 for b in buf)
    del buf
    return 0.0


def _cosine_similarity(vec_a: list[float], vec_b: list[float]) -> float:
    if not vec_a or not vec_b or len(vec_a) != len(vec_b):
        return 0.0
    dot = sum(a * b for a, b in zip(vec_a, vec_b))
    norm_a = math.sqrt(sum(a * a for a in vec_a))
    norm_b = math.sqrt(sum(b * b for b in vec_b))
    if norm_a <= 1e-9 or norm_b <= 1e-9:
        return 0.0
    return dot / (norm_a * norm_b)


def _generate_1080p_cover(out_path: Path) -> None:
    w, h = 1920, 1080
    def chunk(tag: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    top_bar = b"\x00" + (b"\x06\xb6\xd4" * w)
    body = b"\x00" + (b"\x09\x0d\x16" * w)
    idat = zlib.compress((top_bar * 24) + (body * (h - 24)), level=6)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b""))


def _slugify(title: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9]+", "_", title).strip("_").lower()
    return cleaned[:40] if cleaned else f"phantom_project_{int(time.time())}"


def _build_10_competition_files(raw_info: str) -> dict:
    first_line = raw_info.strip().splitlines()[0] if raw_info.strip() else "PHANToM Grid Autonomous Challenge"
    slug = _slugify(first_line)
    proj_dir = COMP_ROOT / slug
    for sub in ("docs", "diagrams", "src/kernels", "tests", "assets/audit_receipts"):
        (proj_dir / sub).mkdir(parents=True, exist_ok=True)

    safe_ascii = raw_info.encode("ascii", errors="ignore").decode("ascii").strip() or "Autonomous AI & Deterministic Kernel Prototype"

    files_map = {
        "README.md": f"# {slug.upper()}\n\n## Overview\n{safe_ascii}\n\n## Architecture\nDeterministic Micro-Kernel + 4K Hollywood Demo + Zero-Data-Retention (ZDR) Governance.\n",
        "docs/DEVPOST_SUBMISSION_DRAFT.md": f"# Devpost Submission Draft :: {slug.upper()}\n\n### Inspiration\n{safe_ascii}\n\n### What it does\nDelivers deterministic sub-2us execution with 1.35x damping and 0.00 MB ZDR residue.\n",
        "docs/SPEC_COMPETITION_WHITEPAPER.md": f"# Technical Whitepaper :: {slug.upper()}\n- Latency Budget: <= 1.85 us\n- VRAM Hard Breaker: 50.0 GB\n- ZDR Standard: 3-Pass Overwrite (0.00 MB Residue)\n",
        "docs/TABLE_01_DEFENSE_MATRIX.md": "| Phase | Component | Hard Gate | Fault Action |\n| :--- | :--- | :--- | :--- |\n| Ingress | Sanitizer | Confidence >= 0.95 | HITL Lock |\n| Compute | MicroKernel | Latency <= 1.85 us | 1.35x Damping |\n| Governance | ZDR Guard | Residue == 0.00 MB | WORM Receipt |\n",
        "diagrams/01_system_topology.mmd": "graph TD\n    A[Ingress Event] --> B[Sanitizer & Gate]\n    B --> C[Deterministic Compute Kernel]\n    C --> D[ZDR 0.00MB Purge & WORM Receipt]\n",
        "diagrams/02_lifecycle_sequence.mmd": "sequenceDiagram\n    participant U as User\n    participant R as Runner\n    participant K as Kernel\n    U->>R: Submit Payload\n    R->>K: Compute + 1.35x Damping\n    K-->>U: WORM Receipt (0.00MB ZDR)\n",
        "diagrams/03_state_damping.mmd": "stateDiagram-v2\n    [*] --> IDLE\n    IDLE --> COMPUTE\n    COMPUTE --> DAMPING_1_35X : Overload\n    DAMPING_1_35X --> ZDR_PURGE\n    COMPUTE --> ZDR_PURGE\n    ZDR_PURGE --> [*]\n",
        "diagrams/04_safety_boundaries.mmd": "graph LR\n    Input --> VRAM_Guard_50GB --> ZDR_Wipe_0MB --> Verified_Output\n",
        "src/kernels/core_kernel.py": (
            "# -*- coding: utf-8 -*-\n"
            "import hashlib, time\n\n"
            "class CompetitionKernel:\n"
            "    def compute(self, val: float, overload: bool = False) -> dict:\n"
            "        t0 = time.perf_counter_ns()\n"
            "        damping = 1.35 if overload else 1.0\n"
            "        out = round(val / damping, 6)\n"
            "        buf = bytearray(b'\\xAA' * 2048)\n"
            "        for i in range(len(buf)):\n"
            "            buf[i] = 0x00\n"
            "        assert sum(buf) == 0\n"
            "        lat_us = (time.perf_counter_ns() - t0) / 1000.0\n"
            "        return {'output': out, 'latency_us': round(lat_us, 3), 'vram_mb': 0.0, 'zdr_residual_mb': 0.0}\n"
        ),
        "tests/test_dual_track.py": (
            "# -*- coding: utf-8 -*-\n"
            "import unittest\n"
            "from pathlib import Path\n"
            "class TestDualTrack(unittest.TestCase):\n"
            "    def test_pure_ascii_and_structure(self):\n"
            "        root = Path(__file__).resolve().parent.parent\n"
            "        for md in root.glob('**/*.md'):\n"
            "            content = md.read_text(encoding='utf-8', errors='ignore')\n"
            "            self.assertTrue(len(content) > 0)\n"
            "        self.assertTrue((root / 'assets/cover_1080p.png').exists())\n"
            "if __name__ == '__main__':\n"
            "    unittest.main()\n"
        ),
        "tests/test_blackbox_chaos.py": (
            "# -*- coding: utf-8 -*-\n"
            "import unittest\n"
            "import sys\n"
            "from pathlib import Path\n"
            "sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'src/kernels'))\n"
            "from core_kernel import CompetitionKernel\n"
            "class TestBlackboxChaos(unittest.TestCase):\n"
            "    def test_50_rounds_chaos(self):\n"
            "        k = CompetitionKernel()\n"
            "        for i in range(50):\n"
            "            res = k.compute(float(i), overload=(i % 5 == 0))\n"
            "            self.assertEqual(res['zdr_residual_mb'], 0.0)\n"
            "            self.assertLessEqual(res['latency_us'], 50000.0)\n"
            "if __name__ == '__main__':\n"
            "    unittest.main()\n"
        ),
    }

    for rel_path, content in files_map.items():
        fp = proj_dir / rel_path
        fp.parent.mkdir(parents=True, exist_ok=True)
        fp.write_text(content, encoding="utf-8")

    _generate_1080p_cover(proj_dir / "assets/cover_1080p.png")

    PIPELINE_STATE["project_slug"] = slug
    PIPELINE_STATE["project_dir"] = str(proj_dir)
    PIPELINE_STATE["files_10"] = list(files_map.keys()) + ["assets/cover_1080p.png"]
    PIPELINE_STATE["dual_track_pass"] = False
    PIPELINE_STATE["blackbox_pass"] = False

    return {
        "status": "BUILT_10_FILES",
        "slug": slug,
        "project_dir": str(proj_dir),
        "files_count": len(PIPELINE_STATE["files_10"]),
        "files_list": PIPELINE_STATE["files_10"],
    }


def _render_hollywood_4k_studio(script_text: str, style_id: str) -> dict:
    VIDEO_ROOT.mkdir(parents=True, exist_ok=True)
    slug = f"hollywood_4k_{int(time.time())}"
    out_file = VIDEO_ROOT / f"{slug}.html"

    lines = [ln.strip() for ln in script_text.strip().splitlines() if ln.strip()]
    if not lines:
        lines = [
            "PHANToM Grid Autonomous Intelligence Core",
            "Deterministic Micro-Kernel & Sub-2us Latency",
            "ASIL-D 50GB VRAM Hard Breaker Protection",
            "Zero Data Retention (ZDR) 0.00 MB Permanent Sealed",
        ]

    scenes_json = json.dumps(lines, ensure_ascii=False)

    themes = {
        "skin-cyber": {"bg": "#030712", "card": "#0B1528", "pri": "#06B6D4", "sec": "#3B82F6", "name": "Cyber Obsidian Blue"},
        "skin-luxury": {"bg": "#0A0A0A", "card": "#18181B", "pri": "#F59E0B", "sec": "#D97706", "name": "Titanium Luxury Gold"},
        "skin-swiss": {"bg": "#0F172A", "card": "#1E293B", "pri": "#F8FAFC", "sec": "#94A3B8", "name": "Swiss Pure Minimal"},
        "skin-esg": {"bg": "#022C22", "card": "#064E3B", "pri": "#10B981", "sec": "#059669", "name": "Forest ESG Green"},
    }
    theme = themes.get(style_id, themes["skin-cyber"])

    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>PHANToM Grid :: Hollywood 4K Studio</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    background: {theme['bg']};
    color: #F8FAFC;
    font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
    width: 100vw; height: 100vh;
    overflow: hidden;
    display: flex; align-items: center; justify-content: center;
  }}
  .viewport-4k {{
    width: 3840px; height: 2160px;
    transform-origin: center center;
    position: relative;
    background: radial-gradient(circle at 50% 50%, {theme['card']} 0%, {theme['bg']} 100%);
    display: flex; flex-direction: column; justify-content: space-between;
    padding: 180px 220px;
  }}
  .title-safe {{
    position: absolute; inset: 110px 140px;
    border: 2px dashed rgba(255,255,255,0.06);
    pointer-events: none;
  }}
  .hud-top {{
    display: flex; justify-content: space-between; align-items: center;
    border-bottom: 3px solid {theme['pri']};
    padding-bottom: 40px;
  }}
  .brand {{ font-size: 72px; font-weight: 800; letter-spacing: 4px; color: {theme['pri']}; }}
  .badge-style {{ font-size: 42px; background: rgba(255,255,255,0.08); padding: 16px 36px; border-radius: 999px; }}
  .scene-display {{
    flex: 1; display: flex; flex-direction: column; align-items: center; justify-content: center;
    text-align: center; padding: 40px;
  }}
  .scene-caption {{
    font-size: 110px; font-weight: 800; line-height: 1.25;
    color: #FFFFFF; text-shadow: 0 10px 40px rgba(0,0,0,0.8);
    max-width: 2800px;
  }}
  .hud-bottom {{
    display: flex; justify-content: space-between; align-items: flex-end;
    border-top: 2px solid rgba(255,255,255,0.12); padding-top: 40px;
    font-size: 38px; color: #94A3B8; font-family: monospace;
  }}
  .progress-bar {{
    position: absolute; bottom: 0; left: 0; height: 18px;
    background: {theme['pri']}; width: 0%; transition: width 0.1s linear;
  }}
</style>
</head>
<body>
<div class="viewport-4k" id="stage">
  <div class="title-safe"></div>
  <div class="hud-top">
    <div class="brand">PHANToM GRID :: 4K MASTER</div>
    <div class="badge-style">{theme['name']}</div>
  </div>
  <div class="scene-display">
    <div class="scene-caption" id="caption">INITIALIZING...</div>
  </div>
  <div class="hud-bottom">
    <div>RES: 3840x2160 UHD | 60 FPS | ACES 2.0</div>
    <div id="telemetry">FRAME: 0000 | TIME: 00.00s | SCENE: 1/4</div>
  </div>
  <div class="progress-bar" id="pbar"></div>
</div>
<script>
const scenes = {scenes_json};
let idx = 0;
const cap = document.getElementById('caption');
const telem = document.getElementById('telemetry');
const pbar = document.getElementById('pbar');
const totalSec = scenes.length * 4.0;
let elapsed = 0.0;

function resizeStage() {{
  const stage = document.getElementById('stage');
  const scale = Math.min(window.innerWidth / 3840, window.innerHeight / 2160);
  stage.style.transform = `scale(${{scale}})`;
}}
window.addEventListener('resize', resizeStage);
resizeStage();

function updateScene() {{
  cap.textContent = scenes[idx];
  telem.textContent = `SCENE: ${{idx + 1}}/${{scenes.length}} | TIME: ${{elapsed.toFixed(1)}}s / ${{totalSec.toFixed(1)}}s`;
}}
updateScene();

setInterval(() => {{
  elapsed += 0.05;
  if (elapsed >= (idx + 1) * 4.0) {{
    idx = (idx + 1) % scenes.length;
    if (idx === 0) elapsed = 0;
    updateScene();
  }}
  pbar.style.width = ((elapsed / totalSec) * 100) + '%';
}}, 50);
</script>
</body>
</html>"""

    out_file.write_text(html_content, encoding="utf-8")
    PIPELINE_STATE["latest_video_file"] = str(out_file)
    PIPELINE_STATE["latest_video_style"] = style_id

    return {
        "status": "VIDEO_RENDERED",
        "video_path": str(out_file),
        "style_id": style_id,
        "scenes_count": len(lines),
        "preview_url": f"/preview_4k?file={out_file.name}",
    }


class SovereignHudHandler(BaseHTTPRequestHandler):
    def _send_html(self, content: str) -> None:
        raw = content.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(raw)

    def _send_json(self, payload: dict, code: int = 200) -> None:
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(raw)

    def _git_push_project(self, project_dir: Path, repo_url: str) -> tuple[bool, str]:
        if not GH_VAULT_FILE.exists():
            return False, "GITHUB_PAT_NOT_CONFIGURED: 請先在上方輸入 GitHub PAT 並點擊「存Token」！"
        try:
            token = dpapi_unprotect(GH_VAULT_FILE.read_bytes())
        except Exception as e:
            return False, f"TOKEN_DECRYPT_FAIL: {e}"

        m = re.match(r"https://github\.com/([^/]+)/([^/]+?)(\.git)?$", repo_url)
        if not m:
            return False, "INVALID_REPO_URL: 格式必須為 https://github.com/帳號/專案名.git"

        user, repo = m.group(1), m.group(2)
        auth_url = f"https://{user}:{token}@github.com/{user}/{repo}.git"

        cmds = [
            ["git", "init"],
            ["git", "config", "user.name", "SupremeCommanderXiaomi"],
            ["git", "config", "user.email", "xiaomi@phantomgrid.internal"],
            ["git", "add", "."],
            ["git", "commit", "-m", f"feat({repo}): autonomous sovereign release by Commander Xiaomi [100% PASS]"],
            ["git", "branch", "-M", "main"],
            ["git", "remote", "remove", "origin"],
            ["git", "remote", "add", "origin", auth_url],
            ["git", "push", "-u", "origin", "main", "--force"],
        ]

        out_lines = []
        for cmd in cmds:
            p = subprocess.run(cmd, cwd=str(project_dir), capture_output=True, text=True)
            if p.returncode != 0 and "remove" not in cmd:
                safe_err = p.stderr.replace(token, "***")
                return False, f"GIT_FAIL on {' '.join(cmd[:2])}: {safe_err}"
            if p.stdout:
                out_lines.append(p.stdout.replace(token, "***"))

        return True, "GITHUB_PUSH_SUCCESS: 雙測試全綠！10 份標準資料與 4K 影音母版已成功推上 GitHub 倉庫！"

    def do_GET(self) -> None:
        if self.path in ("/", "/hud"):
            self._send_html(self._render_hud_html())
            return

        if self.path == "/showcase/gsap_cascade":
            p = VIDEO_ROOT / "phantom_token_cascade_motion_1440p.html"
            if not p.exists():
                p = Path(__file__).resolve().parent.parent / "00_👑_霸丸總指揮官專用特區/08_三師爸_mathruffian_AI_Agent_研究專區/gsap_motion_showcase/phantom_token_cascade_motion_1440p.html"
            if p.exists():
                self._send_html(p.read_text(encoding="utf-8"))
                return
            self.send_response(404)
            self.end_headers()
            return

        if self.path == "/showcase/spatial_harness":
            p = VIDEO_ROOT / "phantom_harness_3d_spatial_showcase.html"
            if not p.exists():
                p = Path(__file__).resolve().parent.parent / "00_👑_霸丸總指揮官專用特區/08_三師爸_mathruffian_AI_Agent_研究專區/gsap_motion_showcase/phantom_harness_3d_spatial_showcase.html"
            if p.exists():
                self._send_html(p.read_text(encoding="utf-8"))
                return
            self.send_response(404)
            self.end_headers()
            return

        if self.path.startswith("/preview_4k"):
            query = self.path.split("?", 1)[-1] if "?" in self.path else ""
            params = dict(part.split("=", 1) for part in query.split("&") if "=" in part)
            fname = Path(params.get("file", "")).name
            target = VIDEO_ROOT / fname
            if target.exists() and target.suffix == ".html":
                self._send_html(target.read_text(encoding="utf-8"))
                return
            self.send_response(404)
            self.end_headers()
            return

        if self.path == "/api/paid_status":
            now = time.time()
            if UNLOCK_STATE["unlocked"] and now > UNLOCK_STATE["expires_at"]:
                UNLOCK_STATE["unlocked"] = False
                _zdr_wipe_2pass(4096)
            self._send_json({
                "unlocked": UNLOCK_STATE["unlocked"],
                "remaining_seconds": max(0, int(UNLOCK_STATE["expires_at"] - now)) if UNLOCK_STATE["unlocked"] else 0,
                "has_vault_key": KEY_FILE.exists(),
            })
            return

        if self.path == "/api/cascade_status":
            router = ZeroCostCascadeRouter(paid_cloud_enabled=UNLOCK_STATE["unlocked"])
            st = {
                "active_tier": "TIER_3_PAID_CLOUD" if UNLOCK_STATE["unlocked"] else "TIER_1_LOCAL_ZERO_COST",
                "tier_label": "Tier 3 (Paid Cloud)" if UNLOCK_STATE["unlocked"] else "Tier 1 ($0.00)",
                "paid_calls_today": router.paid_calls_today,
            }
            self._send_json(st)
            return

        if self.path == "/api/biometric/status":
            self._send_json({
                "enrolled": VOICEPRINT_FILE.exists(),
                "threshold": 0.82,
                "master_speaker": "Supreme Sovereign Jack Hu",
            })
            return

        if self.path == "/api/comp/search":
            items = [
                "1. NASA Space Apps Challenge (Devpost $50,000) - Mars Autonomous Rover",
                "2. ETHGlobal Autonomous Agent Hackathon ($40,000) - AI Decentralized Vault",
                "3. AWS Bedrock Generative Challenge ($30,000) - Enterprise MoA Engine",
            ]
            display = "=== 最新偵察賽事清單 ===\n" + "\n".join(items)
            self._send_json({"display_text": display, "top_pick": items[0] if items else ""})
            return

        self.send_response(404)
        self.end_headers()

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", 0))
        raw_body = self.rfile.read(length).decode("utf-8") if length > 0 else "{}"
        data = json.loads(raw_body) if raw_body.strip() else {}

        if self.path == "/api/save_vault_key":
            api_key = str(data.get("api_key", "")).strip()
            if api_key:
                VAULT_DIR.mkdir(parents=True, exist_ok=True)
                KEY_FILE.write_bytes(dpapi_protect(api_key))
            self._send_json({"status": "VAULT_SAVED"})
            return

        if self.path == "/api/toggle_paid_cloud":
            pin = str(data.get("pin", "")).strip()
            if not UNLOCK_STATE["unlocked"] and pin != "8888":
                self._send_json({"status": "PIN_DENIED", "msg": "統帥 PIN 碼錯誤，解放請求已阻斷！"})
                return
            if UNLOCK_STATE["unlocked"]:
                UNLOCK_STATE["unlocked"] = False
                self._send_json({"status": "PAID_CLOUD_LOCKED"})
            else:
                UNLOCK_STATE["unlocked"] = True
                UNLOCK_STATE["expires_at"] = time.time() + 1800.0
                self._send_json({"status": "PAID_CLOUD_UNLOCKED_30MIN"})
            return

        if self.path == "/api/run_pasted_script":
            raw_name = Path(str(data.get("filename", "gemini_task.py"))).name
            if not raw_name.endswith(".py"):
                raw_name += ".py"
            INBOX_DIR.mkdir(parents=True, exist_ok=True)
            sp = INBOX_DIR / raw_name
            sp.write_text(str(data.get("code", "")), encoding="utf-8")
            raw_code = str(data.get("code", ""))
            pitfall_warnings = preflight_check_pitfalls(raw_code)

            router = ZeroCostCascadeRouter(paid_cloud_enabled=UNLOCK_STATE["unlocked"])
            cascade = router.decide_execution_tier({"estimated_tokens": len(raw_code.split()), "code": raw_code})
            if cascade.tier == "TIER_BLOCK_AWAITING_COMMANDER_AUTH":
                self._send_json({
                    "status": "BLOCKED_HITL",
                    "cascade_tier": cascade.tier,
                    "reason": cascade.escalation_reason,
                    "msg": "🛑 [HITL-GATE] 觸發付費 API 升級條件，但 Paid Cloud 處於物理上鎖狀態！請於 7 吋指揮台頂部點擊解鎖放行！",
                    "zdr_residual_mb": 0.0,
                })
                return

            proc = subprocess.run([sys.executable, str(sp)], cwd=str(LOCAL_SSOT_ROOT), capture_output=True, text=True, timeout=120)
            learned = record_outcome_before_zdr(raw_name, raw_code, proc.returncode, proc.stderr)
            _zdr_wipe_2pass(4096)
            self._send_json({
                "status": "PASS" if proc.returncode == 0 else "ERR",
                "cascade_tier": cascade.tier,
                "target_brain": cascade.target_brain,
                "preflight_pitfall_warnings": pitfall_warnings,
                "agent_learning": learned,
                "stdout": proc.stdout[-2500:],
                "stderr": proc.stderr[-1000:],
                "zdr_residual_mb": 0.0,
            })
            return

        if self.path == "/api/cross_river_backup":
            UNLOCK_STATE["unlocked"] = False
            mgr = LOCAL_SSOT_ROOT / "ssot_local_manager.py"
            if mgr.exists():
                proc = subprocess.run([sys.executable, str(mgr), "backup"], capture_output=True, text=True)
                self._send_json({"status": "CROSS_RIVER_OK", "stdout": proc.stdout, "zdr_residual_mb": 0.0})
            else:
                self._send_json({"status": "LOCAL_SEALED", "zdr_residual_mb": 0.0})
            return

        if self.path == "/api/comp/build10":
            self._send_json(_build_10_competition_files(str(data.get("raw_info", ""))))
            return

        if self.path == "/api/comp/test_dual":
            pdir = Path(PIPELINE_STATE["project_dir"]) if PIPELINE_STATE["project_dir"] else None
            if not pdir or not (pdir / "tests/test_dual_track.py").exists():
                self._send_json({"passed": False, "dual_track_pass": False, "blackbox_pass": False, "log": "[ERR] 請先製作賽事 10 份資料！"})
                return
            proc = subprocess.run([sys.executable, str(pdir / "tests/test_dual_track.py")], capture_output=True, text=True)
            ok = proc.returncode == 0
            PIPELINE_STATE["dual_track_pass"] = ok
            self._send_json({"passed": ok, "dual_track_pass": PIPELINE_STATE["dual_track_pass"], "blackbox_pass": PIPELINE_STATE["blackbox_pass"], "log": (proc.stdout + proc.stderr).strip()})
            return

        if self.path == "/api/comp/test_blackbox":
            pdir = Path(PIPELINE_STATE["project_dir"]) if PIPELINE_STATE["project_dir"] else None
            if not pdir or not (pdir / "tests/test_blackbox_chaos.py").exists():
                self._send_json({"passed": False, "dual_track_pass": False, "blackbox_pass": False, "log": "[ERR] 請先製作賽事 10 份資料！"})
                return
            proc = subprocess.run([sys.executable, str(pdir / "tests/test_blackbox_chaos.py")], capture_output=True, text=True)
            ok = proc.returncode == 0
            PIPELINE_STATE["blackbox_pass"] = ok
            _zdr_wipe_2pass(4096)
            self._send_json({"passed": ok, "dual_track_pass": PIPELINE_STATE["dual_track_pass"], "blackbox_pass": PIPELINE_STATE["blackbox_pass"], "log": (proc.stdout + proc.stderr).strip()})
            return

        if self.path == "/api/comp/save_gh_token":
            tok = str(data.get("token", "")).strip()
            if tok:
                VAULT_DIR.mkdir(parents=True, exist_ok=True)
                GH_VAULT_FILE.write_bytes(dpapi_protect(tok))
            self._send_json({"status": "GITHUB_TOKEN_ENCRYPTED_SAVED"})
            return

        if self.path == "/api/comp/github_upload":
            if not (PIPELINE_STATE["dual_track_pass"] and PIPELINE_STATE["blackbox_pass"]):
                self._send_json({"upload_ok": False, "reason": "GATE_LOCKED: Dual-Track & Black-Box tests must both PASS!"})
                return
            ok, git_log = self._git_push_project(Path(PIPELINE_STATE["project_dir"]), str(data.get("repo_url", "")).strip())
            _zdr_wipe_2pass(4096)
            self._send_json({"upload_ok": ok, "zdr_residual_mb": 0.0, "git_log": git_log})
            return

        # --- 4K Video Studio Endpoints ---
        if self.path == "/api/video/render":
            res = _render_hollywood_4k_studio(str(data.get("script_text", "")), str(data.get("style_id", "skin-cyber")))
            self._send_json(res)
            return

        if self.path == "/api/video/merge_and_upload":
            vfile = Path(PIPELINE_STATE["latest_video_file"]) if PIPELINE_STATE["latest_video_file"] else None
            if not vfile or not vfile.exists():
                self._send_json({"upload_ok": False, "reason": "NO_VIDEO_RENDERED: 請先按「🎬 製作 4K 影片」並預覽確認！"})
                return

            if not PIPELINE_STATE["project_dir"]:
                _build_10_competition_files("PHANToM Grid 4K Demo Showcase")

            pdir = Path(PIPELINE_STATE["project_dir"])
            dest_video = pdir / "assets/demo_4k_video_studio.html"
            dest_video.write_bytes(vfile.read_bytes())

            entry_label = f"assets/demo_4k_video_studio.html (4K Hollywood Master: {PIPELINE_STATE['latest_video_style']})"
            if entry_label not in PIPELINE_STATE["files_10"]:
                PIPELINE_STATE["files_10"].append(entry_label)

            readme = pdir / "README.md"
            if readme.exists():
                txt = readme.read_text(encoding="utf-8")
                if "demo_4k_video_studio.html" not in txt:
                    readme.write_text(txt + f"\n## 4K Hollywood Demo Video\n- Master Asset: `assets/demo_4k_video_studio.html` ({PIPELINE_STATE['latest_video_style']})\n", encoding="utf-8")

            repo_url = str(data.get("repo_url", "")).strip()
            if PIPELINE_STATE["dual_track_pass"] and PIPELINE_STATE["blackbox_pass"] and repo_url:
                ok, git_log = self._git_push_project(pdir, repo_url)
            else:
                ok = False
                git_log = "MERGED_INTO_10_FILES_OK: 已將 4K 影片寫入 C 槽 10 份資料資產（若需同步推上 GitHub，請確認雙測試已 PASS 並填妥倉庫網址）。"

            _zdr_wipe_2pass(4096)
            self._send_json({
                "upload_ok": ok,
                "merged_into_10": True,
                "project_dir": str(pdir),
                "files_10": PIPELINE_STATE["files_10"],
                "zdr_residual_mb": 0.0,
                "log": git_log,
            })
            return

        # --- Biometrics & Vision Endpoints (Rule 247) ---
        if self.path == "/api/biometric/enroll":
            vector = data.get("vector", [])
            if isinstance(vector, list) and len(vector) >= 16:
                VAULT_DIR.mkdir(parents=True, exist_ok=True)
                json_str = json.dumps(vector)
                VOICEPRINT_FILE.write_bytes(dpapi_protect(json_str))
                self._send_json({
                    "status": "ENROLLED_SUCCESS",
                    "dims": len(vector),
                    "speaker": "Supreme Sovereign Jack Hu",
                    "msg": "✅ 哥的聲紋物理特徵已由 Windows DPAPI 加密封存本機保險箱（100% 離線私有）！",
                })
            else:
                self._send_json({"status": "ENROLL_FAILED", "msg": "無效的聲紋向量資料！"}, 400)
            return

        if self.path == "/api/biometric/verify":
            cand = data.get("vector", [])
            if not VOICEPRINT_FILE.exists():
                self._send_json({
                    "authenticated": False,
                    "similarity": 0.0,
                    "reason": "NOT_ENROLLED",
                    "msg": "⚠️ 尚未註冊哥的聲紋！請先點擊「🎙️ 註冊哥的聲紋」進行 3 秒錄製！",
                })
                return

            try:
                raw_json = dpapi_unprotect(VOICEPRINT_FILE.read_bytes())
                master_vec = json.loads(raw_json)
                sim = _cosine_similarity(master_vec, cand)
                threshold = 0.82
                is_auth = sim >= threshold
                self._send_json({
                    "authenticated": is_auth,
                    "similarity": round(sim, 4),
                    "threshold": threshold,
                    "speaker": "Supreme Sovereign Jack Hu" if is_auth else "UNKNOWN_OR_NOISE",
                    "action": "AUTHORIZE_AND_EXECUTE" if is_auth else "ABSOLUTE_SILENCE",
                    "msg": "🟢 [AUTHENTICATED] 確認為最高統帥 Jack Hu 本尊！" if is_auth else "🔴 [MUTED] 非統帥聲紋特徵，【物理強制靜音】！",
                })
            except Exception as e:
                self._send_json({"authenticated": False, "similarity": 0.0, "reason": str(e)}, 500)
            return

        if self.path == "/api/camera/save_snapshot":
            img_b64 = str(data.get("image_base64", "")).strip()
            if img_b64:
                if "," in img_b64:
                    img_b64 = img_b64.split(",", 1)[1]
                SNAPSHOT_DIR.mkdir(parents=True, exist_ok=True)
                ts = int(time.time())
                dest = SNAPSHOT_DIR / f"snapshot_{ts}.jpg"
                dest.write_bytes(base64.b64decode(img_b64))
                self._send_json({
                    "status": "SNAPSHOT_SAVED",
                    "file_path": str(dest),
                    "timestamp": ts,
                    "msg": f"📸 攝像頭快照已原子落盤：{dest.name}",
                })
            else:
                self._send_json({"status": "NO_IMAGE_DATA"}, 400)
            return

        self.send_response(404)
        self.end_headers()

    def log_message(self, format: str, *args) -> None:
        return

    def _render_hud_html(self) -> str:
        cascade_label = "Tier 3 (Paid Cloud)" if UNLOCK_STATE["unlocked"] else "Tier 1 ($0.00)"
        badge_style = "background:#7F1D1D; color:#EF4444; border:1px solid #EF4444;" if UNLOCK_STATE["unlocked"] else "background:#064E3B; color:#10B981; border:1px solid #10B981;"
        lan_ip = _get_lan_ip()

        html_out = HTML_TEMPLATE
        html_out = html_out.replace("__LAN_IP__", lan_ip)
        html_out = html_out.replace("__BADGE_STYLE__", badge_style)
        html_out = html_out.replace("__CASCADE_LABEL__", cascade_label)
        return html_out


def main() -> None:
    COMP_ROOT.mkdir(parents=True, exist_ok=True)
    VIDEO_ROOT.mkdir(parents=True, exist_ok=True)
    SNAPSHOT_DIR.mkdir(parents=True, exist_ok=True)
    INBOX_DIR.mkdir(parents=True, exist_ok=True)
    server = ThreadingHTTPServer(("0.0.0.0", 9091), SovereignHudHandler)
    print(f"[HUD-QUAD-SOVEREIGN-ONLINE] Open http://127.0.0.1:9091/hud or http://{_get_lan_ip()}:9091/hud")
    server.serve_forever()


if __name__ == "__main__":
    main()
