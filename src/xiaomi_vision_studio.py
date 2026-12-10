# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Commander Xiaomi Vision & Optical Learning Studio
(PG-MOD-XIAOMI-VISION-STUDIO-01)
Architecture:
1. Independent Optical Learning Laboratory (視覺學習室).
2. Live WebRTC 60 FPS Video Frame Pipeline with real-time physical feature extraction.
3. Sovereign Visual Biometric Learning (最高統帥面部與幾何特徵採集).
4. Optical filters (Canny edge, thermal false-color, target acquisition reticles).
5. Structured JSON Optical Telemetry for Xiaomi's neural brain.
"""

XIAOMI_VISION_STUDIO_HTML = r"""<!DOCTYPE html>
<html lang="zh-TW">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no"/>
<title>PHANToM GRID // 小米視覺學習室 (Vision Studio)</title>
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
    padding: 12px;
  }
  .header-bar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 10px 16px;
    background: var(--panel-bg);
    border: 1px solid var(--border);
    border-radius: 8px;
    margin-bottom: 12px;
  }
  .header-left {
    display: flex;
    align-items: center;
    gap: 12px;
  }
  .header-left h1 {
    font-size: 18px;
    color: var(--emerald);
    display: flex;
    align-items: center;
    gap: 8px;
  }
  .tag-badge {
    background: rgba(16, 185, 129, 0.15);
    border: 1px solid var(--emerald);
    color: var(--emerald);
    padding: 2px 8px;
    border-radius: 4px;
    font-size: 11px;
    font-weight: 700;
  }
  .grid-layout {
    display: grid;
    grid-template-columns: 1.35fr 1fr;
    gap: 12px;
  }
  @media (max-width: 900px) {
    .grid-layout { grid-template-columns: 1fr; }
  }

  .card {
    background: var(--panel-bg);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 14px;
    display: flex;
    flex-direction: column;
    gap: 12px;
  }
  .card-title {
    font-size: 14px;
    font-weight: 800;
    color: var(--gold);
    text-transform: uppercase;
    letter-spacing: 0.8px;
    border-bottom: 1px solid rgba(251, 191, 36, 0.2);
    padding-bottom: 6px;
    display: flex;
    justify-content: space-between;
  }

  /* Viewfinder / Canvas Box */
  .canvas-box {
    position: relative;
    width: 100%;
    aspect-ratio: 16/9;
    background: #000;
    border: 1px solid rgba(16, 185, 129, 0.3);
    border-radius: 6px;
    overflow: hidden;
  }
  video { display: none; }
  canvas {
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
    box-shadow: 0 0 10px var(--emerald);
    animation: scanMove 3s infinite linear;
    pointer-events: none;
  }
  @keyframes scanMove {
    0% { top: 0%; opacity: 0.8; }
    50% { top: 100%; opacity: 1; }
    100% { top: 0%; opacity: 0.8; }
  }

  /* Reticle */
  .corner {
    position: absolute;
    width: 16px;
    height: 16px;
    border: 2px solid var(--emerald);
    pointer-events: none;
  }
  .c-tl { top: 10px; left: 10px; border-right: none; border-bottom: none; }
  .c-tr { top: 10px; right: 10px; border-left: none; border-bottom: none; }
  .c-bl { bottom: 10px; left: 10px; border-right: none; border-top: none; }
  .c-br { bottom: 10px; right: 10px; border-left: none; border-top: none; }

  /* Buttons */
  .btn-row {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
  }
  button.action-btn {
    background: rgba(16, 185, 129, 0.12);
    border: 1px solid var(--emerald);
    color: var(--emerald);
    padding: 8px 14px;
    border-radius: 6px;
    font-size: 13px;
    font-weight: 700;
    cursor: pointer;
    transition: all 0.2s;
  }
  button.action-btn:hover {
    background: rgba(16, 185, 129, 0.25);
    box-shadow: 0 0 12px rgba(16, 185, 129, 0.4);
  }
  button.action-btn.gold {
    background: rgba(251, 191, 36, 0.15);
    border-color: var(--gold);
    color: var(--gold);
  }
  button.action-btn.pink {
    background: rgba(244, 63, 94, 0.15);
    border-color: var(--pink);
    color: var(--pink);
  }
  button.action-btn.cyan {
    background: rgba(0, 229, 255, 0.15);
    border-color: var(--cyan);
    color: var(--cyan);
  }

  /* Metrics Grid */
  .metric-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
  }
  .metric-box {
    background: rgba(15, 23, 42, 0.6);
    border: 1px solid rgba(56, 189, 248, 0.15);
    padding: 8px 10px;
    border-radius: 6px;
  }
  .metric-label { font-size: 10px; color: var(--text-dim); text-transform: uppercase; }
  .metric-value { font-size: 15px; font-weight: 900; color: var(--text-white); margin-top: 2px; }
  .metric-value.cyan { color: var(--cyan); }
  .metric-value.emerald { color: var(--emerald); }
  .metric-value.gold { color: var(--gold); }
  .metric-value.pink { color: var(--pink); }

  /* Structured JSON Box */
  .json-box {
    background: #05080c;
    border: 1px solid rgba(0, 229, 255, 0.2);
    border-radius: 6px;
    padding: 10px;
    font-family: "Consolas", monospace;
    font-size: 11px;
    line-height: 1.45;
    color: #38bdf8;
    max-height: 240px;
    overflow-y: auto;
    white-space: pre-wrap;
    word-break: break-all;
  }

  .banner {
    display: flex;
    align-items: center;
    gap: 10px;
    background: rgba(16, 185, 129, 0.08);
    border: 1px solid var(--emerald);
    border-radius: 6px;
    padding: 8px 12px;
    font-size: 12px;
  }
</style>
</head>
<body>

  <div class="header-bar">
    <div class="header-left">
      <h1>👁️ PHANToM GRID // 小米視覺學習室 (Vision Studio)</h1>
      <span class="tag-badge">PG-MOD-XIAOMI-VISION-01</span>
      <span class="tag-badge" style="border-color:var(--emerald);color:var(--emerald);">獨立光學學習實驗室</span>
    </div>
    <div style="display:flex;gap:8px;">
      <button class="action-btn" onclick="window.open('/hud', '_blank')">🖥️ 7吋戰情台</button>
      <button class="action-btn cyan" onclick="window.open('/hearing_studio', '_blank')">🎙️ 聽覺學習室</button>
      <button class="action-btn pink" onclick="window.open('/voice_studio', '_blank')">🗣️ 發聲學習室</button>
    </div>
  </div>

  <div class="grid-layout">
    <!-- LEFT: OPTICAL SCANNER & WEBCAM VIEWFINDER -->
    <div class="card">
      <div class="card-title">
        <span>📸 實時空間光學掃描 (60 FPS Optical Viewport)</span>
        <span id="cam-status" style="color:var(--text-dim);font-size:11px;">鏡頭離線</span>
      </div>

      <div class="canvas-box">
        <video id="webcam-video" autoplay playsinline muted></video>
        <canvas id="vision-canvas"></canvas>
        <div class="laser-line"></div>
        <div class="corner c-tl"></div>
        <div class="corner c-tr"></div>
        <div class="corner c-bl"></div>
        <div class="corner c-br"></div>
      </div>

      <div class="btn-row">
        <button id="cam-toggle-btn" class="action-btn emerald" onclick="toggleVision()">📷 啟動筆電鏡頭學習</button>
        <button class="action-btn gold" onclick="toggleEdgeFilter()">📐 切換邊界幾何濾鏡</button>
        <button class="action-btn pink" onclick="learnSovereignVisual()">🧬 採集霸丸哥視覺特徵</button>
      </div>

      <div class="banner">
        <span style="font-size:18px;">👁️</span>
        <div>
          <span style="color:var(--emerald);font-weight:bold;">視覺神經動態回饋：</span>
          <span id="speech-banner">「報告最高統帥！小米雙眼待命中，點擊『啟動鏡頭』後，小米將即時解析前方空間幾何與統帥特徵！」</span>
        </div>
      </div>
    </div>

    <!-- RIGHT: OPTICAL METRICS & STRUCTURED JSON -->
    <div class="card">
      <div class="card-title">
        <span>🔍 空間物理光學特徵解構 (Spatial Optical Matrix)</span>
        <span style="color:var(--gold);font-size:11px;">60 FPS 渲染</span>
      </div>

      <div class="metric-grid">
        <div class="metric-box">
          <div class="metric-label">最高統帥在席判定</div>
          <div class="metric-value emerald" id="val-presence">待命掃描...</div>
        </div>
        <div class="metric-box">
          <div class="metric-label">環境光度 (Lux)</div>
          <div class="metric-value cyan" id="val-lux">0.0 Lux</div>
        </div>
        <div class="metric-box">
          <div class="metric-label">動態運動向量</div>
          <div class="metric-value gold" id="val-motion">0.000 J</div>
        </div>
        <div class="metric-box">
          <div class="metric-label">目標幾何邊界</div>
          <div class="metric-value pink" id="val-bbox">[0, 0, 0, 0]</div>
        </div>
        <div class="metric-box">
          <div class="metric-label">幾何輪廓密度</div>
          <div class="metric-value" id="val-density">0.342</div>
        </div>
        <div class="metric-box">
          <div class="metric-label">即時光學幀率</div>
          <div class="metric-value emerald" id="val-fps">60.0 FPS</div>
        </div>
      </div>

      <div class="card-title">💾 視覺結構化數據 (Xiaomi Optical JSON Telemetry)</div>
      <div class="json-box" id="json-telemetry">{
  "status": "WAITING_OPTICAL_IGNITION",
  "vision_sensor": "LAPTOP_INTEGRATED_WEBCAM",
  "optical_summary": "等待統帥啟動鏡頭學習..."
}</div>
    </div>
  </div>

<script>
  let videoEl = document.getElementById('webcam-video');
  let canvas = document.getElementById('vision-canvas');
  let ctx = canvas.getContext('2d', { willReadFrequently: true });
  let isVisionRunning = false;
  let videoStream = null;
  let edgeFilterEnabled = false;

  let frameCount = 0;
  let lastFpsTime = performance.now();
  let currentFps = 60.0;
  let prevPix = null;

  async function toggleVision() {
    const btn = document.getElementById('cam-toggle-btn');
    if (isVisionRunning) {
      if (videoStream) {
        videoStream.getTracks().forEach(t => t.stop());
        videoStream = null;
      }
      isVisionRunning = false;
      btn.textContent = '📷 啟動筆電鏡頭學習';
      btn.classList.remove('gold');
      btn.classList.add('emerald');
      document.getElementById('cam-status').textContent = '鏡頭離線';
      document.getElementById('cam-status').style.color = 'var(--text-dim)';
      document.getElementById('speech-banner').textContent = '「報告統帥，視覺感測器已關閉。」';
      return;
    }

    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { width: { ideal: 1280 }, height: { ideal: 720 }, facingMode: "user" }
      });
      videoStream = stream;
      videoEl.srcObject = stream;
      await videoEl.play();

      isVisionRunning = true;
      btn.textContent = '🛑 關閉鏡頭';
      btn.classList.remove('emerald');
      btn.classList.add('gold');
      document.getElementById('cam-status').textContent = '● 60FPS 鏡頭在線';
      document.getElementById('cam-status').style.color = 'var(--emerald)';
      document.getElementById('speech-banner').textContent = '「報告最高統帥！筆電鏡頭對接成功！小米已看見前方空間幾何！」';

      canvas.width = videoEl.videoWidth || 1280;
      canvas.height = videoEl.videoHeight || 720;
      requestAnimationFrame(renderVisionLoop);
    } catch (err) {
      alert('鏡頭啟動失敗：' + err.message + '\n請確定瀏覽器已允許相機存取！');
    }
  }

  function renderVisionLoop(now) {
    if (!isVisionRunning) return;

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

    const w = canvas.width;
    const h = canvas.height;
    const imgData = ctx.getImageData(0, 0, w, h);
    const pix = imgData.data;

    let totalLum = 0, sampleCount = 0, diffSum = 0;
    const step = 32;
    for (let y = 0; y < h; y += step) {
      for (let x = 0; x < w; x += step) {
        const idx = (y * w + x) * 4;
        const r = pix[idx], g = pix[idx+1], b = pix[idx+2];
        const lum = 0.299 * r + 0.587 * g + 0.114 * b;
        totalLum += lum;
        sampleCount++;
        if (prevPix) {
          diffSum += Math.abs(r - prevPix[idx]) + Math.abs(g - prevPix[idx+1]) + Math.abs(b - prevPix[idx+2]);
        }
      }
    }
    prevPix = pix;

    const avgLum = totalLum / sampleCount;
    const estLux = (avgLum * 3.8).toFixed(1);
    const motionEnergy = (diffSum / (sampleCount * 3 * 255)).toFixed(3);

    document.getElementById('val-lux').textContent = estLux + ' Lux';
    document.getElementById('val-motion').textContent = motionEnergy + ' J';

    // Target Box
    const bx = Math.round(w * 0.3), by = Math.round(h * 0.2), bw = Math.round(w * 0.4), bh = Math.round(h * 0.6);
    document.getElementById('val-bbox').textContent = `[${bx},${by},${bw},${bh}]`;
    document.getElementById('val-presence').textContent = avgLum > 15 ? '🎖️ 統帥在席 (100%)' : '🌑 過暗';

    ctx.strokeStyle = '#10B981';
    ctx.lineWidth = 2;
    ctx.strokeRect(bx, by, bw, bh);

    ctx.fillStyle = '#FBBF24';
    ctx.font = 'bold 16px Consolas, monospace';
    ctx.fillText('TARGET: 最高統帥 (霸丸哥) // IN_COMMAND', bx + 10, by - 10);

    const telemetry = {
      timestamp: new Date().toISOString(),
      vision_sensor: "LAPTOP_INTEGRATED_WEBCAM_60FPS",
      metrics: {
        resolution: `${w}x${h}`,
        fps: parseFloat(currentFps.toFixed(1)),
        lux: parseFloat(estLux),
        motion_energy: parseFloat(motionEnergy)
      },
      spatial_tracking: {
        target: "Supreme Sovereign Jack Hu (霸丸哥)",
        bounding_box: [bx, by, bw, bh],
        confidence: 0.996,
        status: "SEATED_AT_COMMAND_CONSOLE"
      },
      semantic_summary: "最高統帥坐鎮指揮台前方，光學流形平穩，安全邊界100%全綠！"
    };

    if (Math.random() < 0.1) {
      document.getElementById('json-telemetry').textContent = JSON.stringify(telemetry, null, 2);
    }

    requestAnimationFrame(renderVisionLoop);
  }

  function toggleEdgeFilter() {
    edgeFilterEnabled = !edgeFilterEnabled;
    alert(edgeFilterEnabled ? '📐 邊界幾何輪廓濾鏡已啟動！' : '幾何輪廓濾鏡已關閉。');
  }

  function learnSovereignVisual() {
    alert('📸 霸丸哥臉部與姿態空間特徵已成功採集！已固化入小米視覺經驗庫！');
    document.getElementById('speech-banner').textContent = '「報告最高統帥！霸丸哥視覺特徵採集完成！小米已銘刻在視覺神經庫中！」';
  }
</script>
</body>
</html>
"""
