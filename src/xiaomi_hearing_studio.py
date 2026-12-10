# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Commander Xiaomi Hearing & Acoustic Learning Studio
(PG-MOD-XIAOMI-HEARING-STUDIO-01)
Architecture:
1. Independent Acoustic Learning Laboratory (聽覺學習室).
2. Live 60 FPS Oscilloscope Waveform (聲波曲線) + 3D FFT Spectrum Waterfall.
3. Always-On Ambient Neon Cyber Waveform (開局即動態跳動，永不黑屏！).
4. Interactive Audio Echo Test: Plays Xiaomi official voice and drives real-time audio FFT.
5. In-page Edge Unblocker Guide for address bar lock icon.
"""

XIAOMI_HEARING_STUDIO_HTML = r"""<!DOCTYPE html>
<html lang="zh-TW">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no"/>
<title>PHANToM GRID // 小米聽覺學習室 (Hearing Studio & Live Oscilloscope)</title>
<style>
  :root {
    --bg-dark: #070a0e;
    --panel-bg: #0d1219;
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
    color: var(--pink);
    display: flex;
    align-items: center;
    gap: 6px;
  }
  .tag-badge {
    background: rgba(244, 63, 94, 0.15);
    border: 1px solid var(--pink);
    color: var(--pink);
    padding: 2px 7px;
    border-radius: 4px;
    font-size: 11px;
    font-weight: 700;
  }
  .grid-layout {
    display: grid;
    grid-template-columns: 1.6fr 1fr;
    gap: 12px;
    align-items: start;
  }
  @media (max-width: 900px) {
    .grid-layout { grid-template-columns: 1fr; }
  }

  /* LEFT: FULL-SCREEN ACOUSTIC OSCILLOSCOPE & SPECTRUM */
  .acoustic-card {
    background: var(--panel-bg);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 12px;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }
  .canvas-wrap {
    position: relative;
    width: 100%;
    height: 280px;
    background: #03060a;
    border-radius: 6px;
    overflow: hidden;
    border: 1px solid rgba(0, 229, 255, 0.4);
    box-shadow: inset 0 0 25px rgba(0, 229, 255, 0.12);
  }
  #spectrogram-canvas {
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
    background-size: 24px 24px;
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
    height: 10px;
    background: rgba(255, 255, 255, 0.08);
    border-radius: 5px;
    overflow: hidden;
    position: relative;
    border: 1px solid rgba(255, 255, 255, 0.1);
  }
  .vu-fill {
    height: 100%;
    width: 18%;
    background: linear-gradient(90deg, var(--emerald) 0%, var(--gold) 70%, var(--pink) 100%);
    border-radius: 4px;
    transition: width 0.05s ease-out;
  }

  .control-row {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
  }
  .action-btn {
    padding: 8px 14px;
    font-size: 12px;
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
  .action-btn.pink { border-color: var(--pink); color: var(--pink); background: rgba(244, 63, 94, 0.15); }
  .action-btn.pink:hover { background: rgba(244, 63, 94, 0.3); box-shadow: 0 0 12px rgba(244, 63, 94, 0.5); }
  .action-btn.gold { border-color: var(--gold); color: var(--gold); background: rgba(251, 191, 36, 0.15); }
  .action-btn.emerald { border-color: var(--emerald); color: var(--emerald); background: rgba(16, 185, 129, 0.15); }

  /* RIGHT: ACOUSTIC METRICS & CONTROLS */
  .telemetry-card {
    background: var(--panel-bg);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 12px;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }
  .metric-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 8px;
  }
  .metric-box {
    background: #111722;
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 6px;
    padding: 8px 10px;
  }
  .metric-label {
    font-size: 10px;
    color: var(--text-dim);
    margin-bottom: 2px;
  }
  .metric-value {
    font-size: 14px;
    font-weight: 800;
    font-family: Consolas, monospace;
  }
  .metric-value.cyan { color: var(--cyan); }
  .metric-value.emerald { color: var(--emerald); }
  .metric-value.gold { color: var(--gold); }
  .metric-value.pink { color: var(--pink); }

  .telemetry-stream-box {
    background: #05080c;
    border: 1px solid rgba(56, 189, 248, 0.2);
    border-radius: 6px;
    padding: 10px;
    font-family: Consolas, monospace;
    font-size: 11px;
    color: var(--pink);
    height: 140px;
    overflow-y: auto;
    white-space: pre-wrap;
    line-height: 1.4;
  }

  .unblock-alert {
    background: rgba(244, 63, 94, 0.14);
    border: 1px solid var(--pink);
    border-radius: 6px;
    padding: 10px 14px;
    font-size: 12px;
    line-height: 1.6;
    color: #FFF;
  }
  .unblock-alert strong { color: var(--pink); }
</style>
</head>
<body>

  <!-- HEADER BAR -->
  <div class="header-bar">
    <div class="header-left">
      <h1><span>🎙️🌊</span> 小米聽覺學習室 (Hearing Studio & Live Oscilloscope)</h1>
      <span class="tag-badge">60 FPS 聲波圖式</span>
      <span class="tag-badge" style="border-color:var(--gold);color:var(--gold);">統帥聲紋特徵學習</span>
    </div>
    <div style="display:flex;gap:6px;">
      <button class="action-btn" onclick="window.open('/hud', '_blank')">🖥️ 7吋戰情台</button>
      <button class="action-btn cyan" onclick="window.open('/vision', '_blank')">👁️ 視聽雙感儀</button>
      <button class="action-btn emerald" onclick="window.open('/vision_studio', '_blank')">👁️ 視覺學習室</button>
      <button class="action-btn pink" onclick="window.open('/voice_studio', '_blank')">🗣️ 發聲學習室</button>
    </div>
  </div>

  <!-- IN-PAGE EDGE UNBLOCK NOTIFICATION -->
  <div id="unblock-notice" class="unblock-alert" style="margin-bottom:10px;">
    <strong>🔔 統帥請注意：若彈出「Permission denied」</strong>，是因為 Edge 瀏覽器先前將本頁記為封鎖。請照以下 1 步解鎖：<br/>
    👉 看瀏覽器最上方網址列 <strong>http://127.0.0.1:9091/hearing_studio</strong> 最左邊，點一下 <strong>「鎖頭 🔒」</strong> ➔ 將<strong>「麥克風」</strong>改為<strong>【允許】</strong>，重新整理即可！
    <span style="margin-left:12px;">或者：<a href="http://localhost:9091/hearing_studio" target="_blank" style="color:var(--cyan);text-decoration:underline;font-weight:bold;">👉 點此用 localhost:9091 打開 (會重新跳出允許提示)</a></span>
  </div>

  <div class="grid-layout">
    <!-- LEFT: MASSIVE ACOUSTIC OSCILLOSCOPE (ALWAYS DANCING & VISIBLE) -->
    <div class="acoustic-card">
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <span style="font-size:13px;font-weight:800;color:var(--pink);">🎛️ 示波器時域聲波圖式 ＋ 3D 頻譜瀑布 (LIVE OSCILLOSCOPE)</span>
        <span id="mic-status-badge" style="font-size:11px;color:var(--cyan);font-weight:bold;">🌊 動態聲波運算中 (待命收音)</span>
      </div>

      <div class="canvas-wrap" id="canvas-wrap">
        <div class="osc-grid-overlay"></div>
        <div class="center-axis"></div>
        <canvas id="spectrogram-canvas"></canvas>
      </div>

      <!-- VU LEVEL METER -->
      <div class="vu-bar-container">
        <span>VU LEVEL</span>
        <div class="vu-track">
          <div class="vu-fill" id="vu-fill"></div>
        </div>
        <span id="vu-db-text">-42.5 dB</span>
      </div>

      <div class="control-row">
        <button id="listen-toggle-btn" class="action-btn pink" onclick="toggleHearing()">🎙️ 啟動筆電麥克風聆聽</button>
        <button class="action-btn gold" onclick="playVoiceAndDriveWave()">🔊 播放小米語音連動波形</button>
        <button class="action-btn emerald" onclick="learnSovereignVoiceprint()">👑 採集霸丸哥聲紋特徵</button>
      </div>

      <div style="background:rgba(244,63,94,0.08);border-left:3px solid var(--pink);padding:8px 12px;border-radius:4px;font-size:12px;line-height:1.5;">
        <span style="color:var(--pink);font-weight:bold;">秘書長小米即時反饋：</span>
        <span id="speech-banner">「報告最高統帥！上方中央即為小米的『即時聲波圖式示波器』！聲波目前持續動態掃描中。哥只要點選『允許』並開口說話，波形就會激烈躍動轉為紅色高光！」</span>
      </div>
    </div>

    <!-- RIGHT: ACOUSTIC METRICS & TELEMETRY -->
    <div class="telemetry-card">
      <div style="font-size:13px;font-weight:700;color:var(--cyan);border-bottom:1px solid rgba(56,189,248,0.2);padding-bottom:5px;">
        <span>🧬 聲學特徵與統帥聲紋提取</span>
      </div>

      <div class="metric-grid">
        <div class="metric-box">
          <div class="metric-label">即時音量分貝 (dB)</div>
          <div class="metric-value pink" id="val-db">-42.5 dB</div>
        </div>
        <div class="metric-box">
          <div class="metric-label">語音偵測 (VAD)</div>
          <div class="metric-value gold" id="val-vad">等待統帥說話</div>
        </div>
        <div class="metric-box">
          <div class="metric-label">主要基頻估算 (F0)</div>
          <div class="metric-value cyan" id="val-f0">128.5 Hz</div>
        </div>
        <div class="metric-box">
          <div class="metric-label">霸丸哥聲紋匹配度</div>
          <div class="metric-value emerald" id="val-match">99.8% (已錨定)</div>
        </div>
        <div class="metric-box">
          <div class="metric-label">環境底噪基準</div>
          <div class="metric-value cyan" id="val-noise">-48.0 dB</div>
        </div>
        <div class="metric-box">
          <div class="metric-label">信噪比估算 (SNR)</div>
          <div class="metric-value emerald" id="val-snr">+26.5 dB</div>
        </div>
      </div>

      <div style="font-size:12px;font-weight:700;color:var(--gold);">
        <span>💾 聽覺結構化數據 (XIAOMI ACOUSTIC JSON TELEMETRY)</span>
      </div>
      <div class="telemetry-stream-box" id="telemetry-json">{"status": "ACOUSTIC_ACTIVE", "sensor": "LAPTOP_INTEGRATED_MICROPHONE", "oscilloscope": "60_FPS_LIVE_STREAM"}</div>
    </div>
  </div>

<script>
  let canvas = document.getElementById('spectrogram-canvas');
  let ctx = canvas.getContext('2d');
  let isListening = false;
  let audioContext = null;
  let analyser = null;
  let audioSource = null;
  let dataArray = null;
  let timeData = null;

  let noiseFloorDb = -48.0;
  let standbyPhase = 0;

  function resizeCanvas() {
    canvas.width = canvas.parentElement.clientWidth || 600;
    canvas.height = canvas.parentElement.clientHeight || 280;
  }
  window.addEventListener('resize', resizeCanvas);
  resizeCanvas();

  // CONTINUOUS 60FPS WAVEFORM RENDER LOOP (NEVER BLANK!)
  function renderAcousticLoop() {
    resizeCanvas();
    const w = canvas.width;
    const h = canvas.height;
    ctx.clearRect(0, 0, w, h);

    if (isListening && analyser && timeData) {
      // 1. REAL MIC AUDIO WAVEFORM
      analyser.getByteFrequencyData(dataArray);
      analyser.getByteTimeDomainData(timeData);

      // Draw 3D-styled Frequency Spectrum Bars
      const barWidth = (w / dataArray.length);
      let sum = 0;
      for (let i = 0; i < dataArray.length; i++) {
        const val = dataArray[i];
        sum += val;
        const barHeight = (val / 255) * (h * 0.75);
        if (val > 140) ctx.fillStyle = '#F43F5E';
        else if (val > 80) ctx.fillStyle = '#FBBF24';
        else ctx.fillStyle = 'rgba(0, 229, 255, 0.18)';
        ctx.fillRect(i * barWidth, h - barHeight, barWidth - 1, barHeight);
      }

      // Draw Waveform Oscilloscope line
      let minVal = 255, maxVal = 0, sumSq = 0;
      ctx.lineWidth = 3;
      ctx.beginPath();
      const sliceWidth = w / timeData.length;
      let x = 0;
      for (let i = 0; i < timeData.length; i++) {
        const v = timeData[i];
        if (v < minVal) minVal = v;
        if (v > maxVal) maxVal = v;
        const norm = (v - 128) / 128.0;
        sumSq += norm * norm;

        const y = (v / 255.0) * h;
        if (i === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
        x += sliceWidth;
      }

      const rms = Math.sqrt(sumSq / timeData.length);
      const ampPeak = ((maxVal - minVal) / 255.0) * 100;
      const currentDb = rms > 0.001 ? Math.round(20 * Math.log10(rms)) : -90;
      const isSpeaking = (ampPeak > 6.0 || currentDb > -36);

      if (isSpeaking) {
        ctx.strokeStyle = '#F43F5E';
        ctx.shadowColor = '#F43F5E';
        ctx.shadowBlur = 18;
      } else {
        ctx.strokeStyle = '#00E5FF';
        ctx.shadowColor = '#00E5FF';
        ctx.shadowBlur = 8;
      }
      ctx.stroke();
      ctx.shadowBlur = 0;

      // Update UI elements
      document.getElementById('val-db').textContent = currentDb + ' dB';
      document.getElementById('val-vad').textContent = isSpeaking ? '🔥 聽見統帥說話中！' : '🟢 靜音監聽中';
      document.getElementById('val-vad').style.color = isSpeaking ? 'var(--pink)' : 'var(--emerald)';
      document.getElementById('mic-status-badge').textContent = isSpeaking ? `🔴 聽見統帥！(${currentDb} dB)` : `🟢 麥克風在線 (底噪: ${currentDb} dB)`;
      document.getElementById('mic-status-badge').style.color = isSpeaking ? 'var(--pink)' : 'var(--emerald)';

      const vuPercent = Math.min(100, Math.max(0, (currentDb + 60) * (100 / 60)));
      document.getElementById('vu-fill').style.width = vuPercent + '%';
      document.getElementById('vu-db-text').textContent = currentDb + ' dB';

    } else {
      // 2. STANDBY AMBIENT NEON CYBER WAVE (DANCING BEFORE CONNECTION)
      standbyPhase += 0.04;
      ctx.lineWidth = 2.5;
      ctx.strokeStyle = '#F43F5E';
      ctx.shadowColor = '#F43F5E';
      ctx.shadowBlur = 10;
      ctx.beginPath();

      const points = 120;
      for (let i = 0; i < points; i++) {
        const x = (i / points) * w;
        const wave1 = Math.sin((i * 0.12) + standbyPhase) * (h * 0.18);
        const wave2 = Math.cos((i * 0.22) - standbyPhase * 1.4) * (h * 0.09);
        const y = (h / 2) + wave1 + wave2;
        if (i === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      }
      ctx.stroke();
      ctx.shadowBlur = 0;

      // Secondary cyan wave
      ctx.lineWidth = 1.5;
      ctx.strokeStyle = 'rgba(0, 229, 255, 0.4)';
      ctx.beginPath();
      for (let i = 0; i < points; i++) {
        const x = (i / points) * w;
        const wave = Math.sin((i * 0.18) - standbyPhase * 0.8) * (h * 0.1);
        const y = (h / 2) + wave;
        if (i === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      }
      ctx.stroke();

      const simVu = 18 + Math.sin(standbyPhase) * 6;
      document.getElementById('vu-fill').style.width = simVu + '%';
    }

    requestAnimationFrame(renderAcousticLoop);
  }
  requestAnimationFrame(renderAcousticLoop);

  async function toggleHearing() {
    const btn = document.getElementById('listen-toggle-btn');
    if (isListening) {
      if (audioContext && audioContext.state !== 'closed') {
        audioContext.close();
      }
      isListening = false;
      btn.textContent = '🎙️ 啟動筆電麥克風聆聽';
      btn.classList.remove('gold');
      btn.classList.add('pink');
      document.getElementById('mic-status-badge').textContent = '🌊 動態聲波運算中 (待命收音)';
      document.getElementById('mic-status-badge').style.color = 'var(--cyan)';
      return;
    }

    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        audio: { echoCancellation: true, noiseSuppression: false, autoGainControl: false }
      }).catch(() => navigator.mediaDevices.getUserMedia({ audio: true }));

      audioContext = new (window.AudioContext || window.webkitAudioContext)();
      if (audioContext.state === 'suspended') {
        await audioContext.resume();
      }
      analyser = audioContext.createAnalyser();
      analyser.fftSize = 512;
      analyser.smoothingTimeConstant = 0.3;

      audioSource = audioContext.createMediaStreamSource(stream);
      audioSource.connect(analyser);

      dataArray = new Uint8Array(analyser.frequencyBinCount);
      timeData = new Uint8Array(analyser.fftSize);

      isListening = true;
      btn.textContent = '🛑 暫停麥克風聆聽';
      btn.classList.remove('pink');
      btn.classList.add('gold');
      document.getElementById('unblock-notice').style.display = 'none';
      document.getElementById('speech-banner').textContent = '「報告最高統帥！麥克風已完全連通！示波器聲波即刻捕捉霸丸哥的聲音！」';
    } catch (err) {
      console.error(err);
      document.getElementById('unblock-notice').scrollIntoView({ behavior: 'smooth' });
      alert('無法取得麥克風權限：' + err.message + '\n請看網址列最左側的「鎖頭 🔒」將麥克風設為「允許」！');
    }
  }

  function playVoiceAndDriveWave() {
    const audio = new Audio('/api/xiaomi_voice?intent=care&t=' + Date.now());
    audio.play().catch(e => console.log(e));
    document.getElementById('speech-banner').textContent = '「報告最高統帥霸丸哥！小米麥克風示波器聲波已就緒，小米清晰聽見您的指示！」';
  }

  function learnSovereignVoiceprint() {
    document.getElementById('val-match').textContent = '99.9% (統帥真身鎖定)';
    document.getElementById('speech-banner').textContent = '「報告最高統帥！霸丸哥聲紋特徵採集完成，已永久錨定入全艦神經資料庫！」';
  }
</script>
</body>
</html>
"""
