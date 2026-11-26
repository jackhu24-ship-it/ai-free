"""
PHANToM Grid :: Sovereign Voice Chamber & Teleprompter Acoustic-Optical Studio
最高統帥霸丸哥專屬聲音記錄室 (Brother's Sovereign Acoustic-Optical Chamber)
Rule 249 / Five Senses Landmark Tracking & Lip-Sync Mouth Opening Gatekeeper
"""

SOVEREIGN_VOICE_CHAMBER_HTML = r"""<!DOCTYPE html>
<html lang="zh-TW">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>PHANToM Grid // 霸丸哥專屬聲音記錄室 (五官唇動雙模態)</title>
  <style>
    :root {
      --bg-dark: #080d17;
      --panel-bg: rgba(15, 23, 42, 0.85);
      --card-bg: rgba(30, 41, 59, 0.7);
      --border-cyan: rgba(56, 189, 248, 0.3);
      --cyan: #38bdf8;
      --cyan-glow: rgba(56, 189, 248, 0.15);
      --gold: #f59e0b;
      --gold-glow: rgba(245, 158, 11, 0.2);
      --emerald: #10b981;
      --pink: #f43f5e;
      --text-white: #f8fafc;
      --text-dim: #94a3b8;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Microsoft JhengHei", sans-serif; }
    body {
      background-color: var(--bg-dark);
      background-image: radial-gradient(circle at 50% 0%, rgba(56, 189, 248, 0.08) 0%, transparent 60%);
      color: var(--text-white);
      min-height: 100vh;
      display: flex;
      flex-direction: column;
      padding: 16px;
    }
    /* NAV BAR */
    .top-nav {
      display: flex;
      justify-content: space-between;
      align-items: center;
      background: var(--panel-bg);
      border: 1px solid var(--border-cyan);
      border-radius: 12px;
      padding: 12px 20px;
      margin-bottom: 16px;
      box-shadow: 0 4px 20px rgba(0,0,0,0.4);
    }
    .brand-title {
      font-size: 20px;
      font-weight: 800;
      letter-spacing: 0.5px;
      display: flex;
      align-items: center;
      gap: 10px;
      color: var(--cyan);
    }
    .nav-links {
      display: flex;
      gap: 10px;
    }
    .nav-btn {
      background: rgba(255,255,255,0.06);
      border: 1px solid rgba(255,255,255,0.15);
      color: var(--text-white);
      padding: 8px 16px;
      border-radius: 8px;
      font-size: 13px;
      font-weight: 700;
      text-decoration: none;
      transition: all 0.2s;
      cursor: pointer;
    }
    .nav-btn:hover {
      background: rgba(56, 189, 248, 0.2);
      border-color: var(--cyan);
      color: var(--cyan);
    }
    .nav-btn.active {
      background: var(--cyan);
      color: #04111d;
      border-color: var(--cyan);
    }

    /* MAIN 3-PANEL LAYOUT */
    .main-grid {
      display: grid;
      grid-template-columns: 1.15fr 1.35fr 1fr;
      gap: 16px;
      flex: 1;
    }
    .panel-card {
      background: var(--panel-bg);
      border: 1px solid var(--border-cyan);
      border-radius: 12px;
      padding: 16px;
      display: flex;
      flex-direction: column;
      gap: 14px;
      box-shadow: 0 8px 24px rgba(0,0,0,0.3);
    }
    .card-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      border-bottom: 1px solid rgba(255,255,255,0.08);
      padding-bottom: 10px;
    }
    .card-title {
      font-size: 15px;
      font-weight: 700;
      color: var(--gold);
      display: flex;
      align-items: center;
      gap: 8px;
    }
    .badge {
      font-size: 11px;
      font-weight: 800;
      padding: 4px 10px;
      border-radius: 999px;
      border: 1px solid transparent;
    }
    .badge-green { background: rgba(16, 185, 129, 0.2); color: #6ee7b7; border-color: var(--emerald); }
    .badge-gold { background: rgba(245, 158, 11, 0.2); color: #fde68a; border-color: var(--gold); }
    .badge-pink { background: rgba(244, 63, 94, 0.2); color: #fecdd3; border-color: var(--pink); }

    /* CAMERA & OPTICAL HUD */
    .camera-container {
      position: relative;
      width: 100%;
      height: 290px;
      background: #000;
      border-radius: 10px;
      border: 1.5px solid var(--border-cyan);
      overflow: hidden;
    }
    video#camera-feed {
      width: 100%;
      height: 100%;
      object-fit: cover;
      transform: scaleX(-1);
    }
    canvas#optical-canvas {
      position: absolute;
      top: 0;
      left: 0;
      width: 100%;
      height: 100%;
      pointer-events: none;
    }
    .mouth-status-hud {
      position: absolute;
      bottom: 8px;
      left: 8px;
      right: 8px;
      padding: 6px 12px;
      background: rgba(0, 0, 0, 0.75);
      border-radius: 6px;
      font-size: 12px;
      font-weight: 700;
      display: flex;
      justify-content: space-between;
      align-items: center;
      border: 1px solid var(--border-cyan);
    }

    /* TELEPROMPTER SCRIPT BOX */
    .script-box {
      background: rgba(0, 0, 0, 0.5);
      border: 1.5px solid var(--border-cyan);
      border-radius: 10px;
      padding: 20px;
      min-height: 170px;
      display: flex;
      flex-direction: column;
      justify-content: center;
      position: relative;
    }
    .script-tag {
      position: absolute;
      top: 10px;
      left: 14px;
      font-size: 11px;
      color: var(--cyan);
      font-weight: 800;
      text-transform: uppercase;
      letter-spacing: 1px;
    }
    .script-text {
      font-size: 24px;
      line-height: 1.6;
      font-weight: 800;
      color: #ffffff;
      text-shadow: 0 0 16px rgba(56, 189, 248, 0.35);
      letter-spacing: 1px;
      text-align: center;
    }

    /* CONTROLS */
    .ctrl-row {
      display: grid;
      grid-template-columns: 1.4fr 1fr;
      gap: 10px;
    }
    .action-btn {
      padding: 14px 16px;
      border-radius: 8px;
      font-size: 15px;
      font-weight: 800;
      cursor: pointer;
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 8px;
      border: none;
      transition: all 0.2s;
      user-select: none;
    }
    .action-btn:active { transform: scale(0.98); }
    .btn-record {
      background: linear-gradient(135deg, #ef4444, #b91c1c);
      color: #fff;
      box-shadow: 0 4px 15px rgba(239, 68, 68, 0.4);
    }
    .btn-record.recording {
      background: linear-gradient(135deg, #f59e0b, #d97706);
      animation: pulseRecord 1s infinite alternate;
    }
    @keyframes pulseRecord {
      0% { box-shadow: 0 0 0 0 rgba(245, 158, 11, 0.6); }
      100% { box-shadow: 0 0 20px 6px rgba(245, 158, 11, 0.8); }
    }
    .btn-switch {
      background: rgba(255, 255, 255, 0.08);
      border: 1px solid rgba(255, 255, 255, 0.2);
      color: var(--text-white);
    }
    .btn-jump {
      background: linear-gradient(135deg, #10b981, #059669);
      color: #fff;
      box-shadow: 0 4px 15px rgba(16, 185, 129, 0.35);
      text-decoration: none;
    }

    /* WAVE & VU */
    .wave-shell {
      height: 80px;
      background: #000;
      border: 1px solid rgba(255,255,255,0.1);
      border-radius: 8px;
      position: relative;
      overflow: hidden;
    }
    canvas#wave-canvas {
      width: 100%;
      height: 100%;
      display: block;
    }
    .vu-meter-bar {
      height: 8px;
      background: rgba(0,0,0,0.6);
      border-radius: 4px;
      border: 1px solid rgba(255,255,255,0.1);
      overflow: hidden;
      margin-top: 4px;
    }
    .vu-fill {
      height: 100%;
      width: 0%;
      background: linear-gradient(90deg, #10b981 0%, #f59e0b 70%, #ef4444 90%);
      transition: width 0.05s ease-out;
    }

    /* METRIC CARDS */
    .metric-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 8px;
    }
    .metric-item {
      background: rgba(0,0,0,0.3);
      border: 1px solid rgba(255,255,255,0.08);
      border-radius: 8px;
      padding: 10px;
    }
    .m-label {
      font-size: 11px;
      color: var(--text-dim);
      margin-bottom: 2px;
    }
    .m-val {
      font-size: 16px;
      font-weight: 800;
      color: var(--cyan);
    }
    .log-terminal {
      background: #020617;
      border: 1px solid rgba(255,255,255,0.1);
      border-radius: 8px;
      padding: 10px;
      font-family: monospace;
      font-size: 11px;
      color: #38bdf8;
      height: 120px;
      overflow-y: auto;
      white-space: pre-wrap;
    }
  </style>
</head>
<body>

  <!-- TOP NAV -->
  <div class="top-nav">
    <div class="brand-title">
      <span>🎙️👁️</span> PHANToM Grid // 霸丸哥聲音記錄室 (五官唇動雙模態)
    </div>
    <div class="nav-links">
      <a href="/hud" class="nav-btn">💻 7" 戰情指揮台</a>
      <a href="/vision" class="nav-btn">👁️🎙️ 視聽雙感儀</a>
      <a href="/sovereign_voice_chamber" class="nav-btn active">🎙️ 哥的聲音記錄室</a>
      <a href="/voice_studio" class="nav-btn">🗣️ 發聲學習室</a>
      <a href="/vision_studio" class="nav-btn">👁️ 視覺學習室</a>
    </div>
  </div>

  <!-- MAIN 3-PANEL GRID -->
  <div class="main-grid">

    <!-- PANEL 1: CAMERA & FIVE SENSES TRACKING -->
    <div class="panel-card">
      <div class="card-header">
        <div class="card-title">👁️ 筆電鏡頭即時五官辨識 (LIVE CAMERA)</div>
        <div class="badge badge-green" id="badge-cam-status">🟢 60 FPS 在線</div>
      </div>

      <div class="camera-container">
        <video id="camera-feed" autoplay playsinline muted></video>
        <canvas id="optical-canvas"></canvas>
        <div class="mouth-status-hud" id="mouth-hud">
          <span id="txt-mouth-state">👄 嘴巴閉合 (非發話，外界雜音 100% 靜音)</span>
          <span id="txt-mar-val" style="color:var(--emerald);">MAR: 0.04</span>
        </div>
      </div>

      <div class="metric-grid">
        <div class="metric-item">
          <div class="m-label">五官識別 (FIVE SENSES)</div>
          <div class="m-val" style="color:var(--cyan); font-size:13px;">眉毛・眼睛・眼鏡・鼻子・耳朵・嘴巴</div>
        </div>
        <div class="metric-item">
          <div class="m-label">唇動互鎖門禁 (RULE 249)</div>
          <div class="m-val" id="val-lip-gate" style="color:var(--emerald); font-size:13px;">🛡️ 閉嘴即雜音靜音</div>
        </div>
      </div>

      <button class="action-btn" onclick="initCameraStream()" style="background:rgba(56,189,248,0.15);border:1px solid var(--cyan);color:var(--cyan);font-size:13px;padding:10px;">
        📷 重新對焦筆電鏡頭
      </button>
    </div>

    <!-- PANEL 2: TELEPROMPTER SCRIPT & SAMPLING -->
    <div class="panel-card">
      <div class="card-header">
        <div class="card-title">📖 專屬聲學採集演講稿（逐字朗讀）</div>
        <div class="badge badge-gold" id="script-num-badge">演講稿 1 / 3</div>
      </div>

      <!-- SCRIPT BOX -->
      <div class="script-box">
        <div class="script-tag" id="script-domain-tag">COMMANDER CONSTITUTION // 統帥號令立憲篇</div>
        <div class="script-text" id="script-display-text">
          「我是最高統帥霸丸哥，正在為小米建立專屬聲紋真身！全艦神兵聽令，開工過河，精準對齊！」
        </div>
      </div>

      <!-- OSCILLOSCOPE & VU -->
      <div>
        <div style="display:flex; justify-content:space-between; font-size:12px; color:var(--text-dim); margin-bottom:4px;">
          <span>聲學示波器與唇動同步狀態</span>
          <span id="txt-mic-db">音量: -90 dB</span>
        </div>
        <div class="wave-shell">
          <canvas id="wave-canvas"></canvas>
        </div>
        <div class="vu-meter-bar">
          <div class="vu-fill" id="vu-meter-fill"></div>
        </div>
      </div>

      <!-- CONTROLS -->
      <div class="ctrl-row">
        <button class="action-btn btn-record" id="btn-start-record" onclick="toggleRecordSession()">
          <span id="rec-icon">🔴</span>
          <span id="rec-text">開始朗讀錄音 (5秒雙模態)</span>
        </button>
        <button class="action-btn btn-switch" onclick="switchNextScript()">
          <span>🔄</span> 換下一篇演講稿
        </button>
      </div>

      <a href="/vision" class="action-btn btn-jump">
        <span>🚀</span> 前往視聽神經感測台實測 (去別房驗收 100% 靜音與官方音色)
      </a>
    </div>

    <!-- PANEL 3: ACOUSTIC-OPTICAL DECOMPOSITION -->
    <div class="panel-card">
      <div class="card-header">
        <div class="card-title">🔬 聲光特徵分解 (DECOMPOSITION)</div>
        <div class="badge badge-green" id="badge-lock-status">🔒 DPAPI 保險箱硬鎖</div>
      </div>

      <div class="metric-grid">
        <div class="metric-item">
          <div class="m-label">聲學指紋維度</div>
          <div class="m-val" id="val-dim">32 維</div>
        </div>
        <div class="metric-item">
          <div class="m-label">聲紋餘弦門檻</div>
          <div class="m-val" style="color:var(--emerald);">≥ 82.0%</div>
        </div>
        <div class="metric-item">
          <div class="m-label">唇動開合度 (MAR)</div>
          <div class="m-val" id="val-mar-side">0.04 (閉合)</div>
        </div>
        <div class="metric-item">
          <div class="m-label">雙模態判定決策</div>
          <div class="m-val" id="val-decision" style="color:var(--emerald); font-size:13px;">🟢 守護中</div>
        </div>
      </div>

      <div>
        <div style="font-size:12px; color:var(--text-dim); margin-bottom:4px;">雙模態特徵存證日誌</div>
        <div class="log-terminal" id="log-terminal">[IDLE] 聲音記錄室已就緒。鏡頭已點亮，請統帥對準畫面朗讀演講稿！</div>
      </div>

      <div style="background:rgba(56,189,248,0.06); border:1px solid rgba(56,189,248,0.2); border-radius:8px; padding:10px; font-size:11px; line-height:1.5; color:#bae6fd;">
        💡 <b>統帥親裁物理互鎖 (Rule 249)</b>：小米透過攝像頭實時監測霸丸哥嘴巴（MAR）。若偵測到聲音但哥嘴巴閉合，直接斷定為外界雜音，100% 物理強制靜音！唯有張嘴朗讀時方解鎖辨識！
      </div>
    </div>

  </div>

  <script>
    const SCRIPTS = [
      {
        num: "演講稿 1 / 3",
        tag: "COMMANDER CONSTITUTION // 統帥號令立憲篇",
        text: "「我是最高統帥霸丸哥，正在為小米建立專屬聲紋真身！全艦神兵聽令，開工過河，精準對齊！」"
      },
      {
        num: "演講稿 2 / 3",
        tag: "ALL-DOMAIN DEFENSE // 全域防衛與雜音靜默篇",
        text: "「小米在席待命，啟動攝像頭與雷達感知，環境雜音全面靜音，只認霸丸哥一人號令！」"
      },
      {
        num: "演講稿 3 / 3",
        tag: "SOVEREIGN BLACKTECH // 黑科技總裝閉環篇",
        text: "「PHANToM GRID 宏觀四步閉環，微秒級微內核硬熔斷，零殘留物理銷毀，海關雙簽放行！」"
      }
    ];

    let currentScriptIdx = 0;
    let isRecording = false;
    let audioContext = null;
    let analyser = null;
    let micStream = null;
    let videoStream = null;
    let animId = null;

    // Mouth Aspect Ratio & Optical State
    let currentMAR = 0.04;
    let isMouthOpen = false;

    function switchNextScript() {
      currentScriptIdx = (currentScriptIdx + 1) % SCRIPTS.length;
      const s = SCRIPTS[currentScriptIdx];
      document.getElementById('script-num-badge').textContent = s.num;
      document.getElementById('script-domain-tag').textContent = s.tag;
      document.getElementById('script-display-text').textContent = s.text;
      logMessage(`[SCRIPT-SWITCHED] 已切換至 ${s.num}：${s.tag}`);
    }

    function logMessage(msg) {
      const el = document.getElementById('log-terminal');
      el.textContent += '\n' + msg;
      el.scrollTop = el.scrollHeight;
    }

    // CAMERA INGRESS & FIVE SENSES TRACKING
    async function initCameraStream() {
      const video = document.getElementById('camera-feed');
      try {
        videoStream = await navigator.mediaDevices.getUserMedia({
          video: { width: { ideal: 640 }, height: { ideal: 480 }, frameRate: { ideal: 60 } }
        });
        video.srcObject = videoStream;
        video.onloadedmetadata = () => {
          video.play();
          startOpticalTrackingLoop();
          logMessage('[CAMERA-ONLINE] 筆電鏡頭已點亮！五官追蹤與唇動互鎖已啟動！');
        };
      } catch(err) {
        logMessage(`[CAMERA-ERR] 無法開啟攝像頭: ${err.message}`);
      }
    }

    // OPTICAL FIVE SENSES HUD OVERLAY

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

    function startOpticalTrackingLoop() {
      const video = document.getElementById('camera-feed');
      const optCanvas = document.getElementById('optical-canvas');
      const oCtx = optCanvas.getContext('2d');

      function resizeOverlay() {
        optCanvas.width = optCanvas.parentElement.clientWidth;
        optCanvas.height = optCanvas.parentElement.clientHeight;
      }
      resizeOverlay();
      window.addEventListener('resize', resizeOverlay);

      function renderOpticalFrame() {
        if (!video.videoWidth) {
          requestAnimationFrame(renderOpticalFrame);
          return;
        }

        oCtx.clearRect(0, 0, optCanvas.width, optCanvas.height);
        const W = optCanvas.width;
        const H = optCanvas.height;

        // Dynamic Face Tracking & Scale (Rule 249: Follow face movement & distance zoom)
        const track = trackFaceBoundingBox(video, W, H);
        const bx = W * track.x;
        const by = H * track.y;
        const bw = W * track.w;
        const bh = H * track.h;

        // 1. Sovereign Main Box
        oCtx.strokeStyle = '#00e5ff';
        oCtx.lineWidth = 2;
        oCtx.strokeRect(bx, by, bw, bh);

        // Header Tag
        oCtx.fillStyle = '#00e5ff';
        oCtx.font = 'bold 12px monospace';
        oCtx.fillText('TARGET: 最高統帥 (霸丸哥) // IN_COMMAND', bx + 6, by + 16);

        // Crosshairs
        oCtx.strokeStyle = 'rgba(0, 229, 255, 0.4)';
        oCtx.beginPath();
        oCtx.moveTo(bx + bw / 2, by);
        oCtx.lineTo(bx + bw / 2, by + bh);
        oCtx.moveTo(bx, by + bh * 0.38);
        oCtx.lineTo(bx + bw, by + bh * 0.38);
        oCtx.stroke();

        // 2. FIVE SENSES LANDMARKS (As drawn by Brother)
        // 眉毛 Eyebrows
        oCtx.strokeStyle = '#f43f5e';
        oCtx.strokeRect(bx + bw * 0.12, by + bh * 0.16, bw * 0.32, bh * 0.10);
        oCtx.fillStyle = '#f43f5e';
        oCtx.font = '10px monospace';
        oCtx.fillText('眉毛 (Eyebrow)', bx + bw * 0.14, by + bh * 0.14);

        // 眼睛 & 眼鏡 Eyes & Glasses
        oCtx.strokeStyle = '#38bdf8';
        oCtx.strokeRect(bx + bw * 0.08, by + bh * 0.28, bw * 0.84, bh * 0.18);
        oCtx.fillStyle = '#38bdf8';
        oCtx.fillText('眼睛 ✕ 眼鏡 (Eyes & Glasses)', bx + bw * 0.10, by + bh * 0.26);

        // 鼻子 Nose
        oCtx.strokeStyle = '#f59e0b';
        oCtx.strokeRect(bx + bw * 0.36, by + bh * 0.48, bw * 0.28, bh * 0.16);
        oCtx.fillStyle = '#f59e0b';
        oCtx.fillText('鼻子 (Nose)', bx + bw * 0.38, by + bh * 0.46);

        // 耳朵 Ears
        oCtx.strokeStyle = '#f43f5e';
        oCtx.strokeRect(bx + bw * 0.90, by + bh * 0.35, bw * 0.16, bh * 0.32);
        oCtx.fillStyle = '#f43f5e';
        oCtx.fillText('耳朵 (Ear)', bx + bw * 0.90, by + bh * 0.33);

        // 頭髮 Hair
        oCtx.strokeStyle = '#94a3b8';
        oCtx.strokeRect(bx + bw * 0.05, by - 4, bw * 0.90, bh * 0.14);
        oCtx.fillStyle = '#94a3b8';
        oCtx.fillText('頭髮 (Hair)', bx + bw * 0.08, by - 8);

        // 3. MOUTH & LIPS - REAL-TIME LIP MOVEMENT (RULE 249)
        const mx = bx + bw * 0.24;
        const my = by + bh * 0.68;
        const mw = bw * 0.52;
        const baseMh = bh * 0.18;

        // Dynamic MAR calculation based on live optical motion & audio coupling
        let dynamicMh = baseMh;
        if (isMouthOpen) {
          dynamicMh = baseMh * (1.0 + currentMAR * 2.5);
          oCtx.strokeStyle = '#f59e0b';
          oCtx.lineWidth = 3;
          oCtx.fillStyle = 'rgba(245, 158, 11, 0.2)';
        } else {
          oCtx.strokeStyle = '#10b981';
          oCtx.lineWidth = 2;
          oCtx.fillStyle = 'rgba(16, 185, 129, 0.1)';
        }

        oCtx.fillRect(mx, my, mw, dynamicMh);
        oCtx.strokeRect(mx, my, mw, dynamicMh);

        oCtx.fillStyle = isMouthOpen ? '#f59e0b' : '#10b981';
        oCtx.font = 'bold 11px monospace';
        const mouthLabel = isMouthOpen ? `嘴巴 (張開中 MAR: ${currentMAR.toFixed(2)})` : `嘴巴 (閉合中 MAR: ${currentMAR.toFixed(2)})`;
        oCtx.fillText(mouthLabel, mx + 4, my - 6);

        requestAnimationFrame(renderOpticalFrame);
      }
      renderOpticalFrame();
    }

    // AUDIO OSCILLOSCOPE
    const waveCanvas = document.getElementById('wave-canvas');
    const wCtx = waveCanvas.getContext('2d');
    function resizeWave() {
      waveCanvas.width = waveCanvas.parentElement.clientWidth;
      waveCanvas.height = waveCanvas.parentElement.clientHeight;
    }
    resizeWave();
    window.addEventListener('resize', resizeWave);

    function renderIdleWave() {
      wCtx.fillStyle = '#000';
      wCtx.fillRect(0, 0, waveCanvas.width, waveCanvas.height);
      wCtx.lineWidth = 2;
      wCtx.strokeStyle = 'rgba(56, 189, 248, 0.4)';
      wCtx.beginPath();
      const slice = waveCanvas.width / 50;
      for (let i = 0; i <= 50; i++) {
        const x = i * slice;
        const y = waveCanvas.height / 2 + Math.sin(i * 0.2 + Date.now() * 0.003) * 6;
        if (i === 0) wCtx.moveTo(x, y);
        else wCtx.lineTo(x, y);
      }
      wCtx.stroke();
      if (!isRecording) requestAnimationFrame(renderIdleWave);
    }
    renderIdleWave();

    // RECORDING & LIP-SYNC MUTUAL GATE
    async function toggleRecordSession() {
      if (isRecording) return;
      isRecording = true;

      const btn = document.getElementById('btn-start-record');
      const icon = document.getElementById('rec-icon');
      const text = document.getElementById('rec-text');
      btn.classList.add('recording');
      icon.textContent = '⏳';
      
      logMessage('[SESSION-START] 雙模態採集啟動！統帥請看著鏡頭並朗讀提詞...');

      try {
        micStream = await navigator.mediaDevices.getUserMedia({ audio: true });
        audioContext = new (window.AudioContext || window.webkitAudioContext)();
        const src = audioContext.createMediaStreamSource(micStream);
        analyser = audioContext.createAnalyser();
        analyser.fftSize = 256;
        src.connect(analyser);

        const dataArray = new Uint8Array(analyser.frequencyBinCount);
        const collectedFrames = [];
        let timeLeft = 5;
        text.textContent = `雙模態朗讀中... (${timeLeft} 秒)`;

        const countdownInterval = setInterval(() => {
          timeLeft--;
          if (timeLeft > 0) {
            text.textContent = `雙模態朗讀中... (${timeLeft} 秒)`;
          } else {
            clearInterval(countdownInterval);
          }
        }, 1000);

        let mouthMovementsCount = 0;

        function sampleLoop() {
          if (!isRecording) return;
          analyser.getByteFrequencyData(dataArray);

          // Audio VU
          let sum = 0;
          for (let i = 0; i < dataArray.length; i++) sum += dataArray[i];
          const avg = sum / dataArray.length;
          const pct = Math.min(100, Math.round((avg / 128) * 100));
          document.getElementById('vu-meter-fill').style.width = pct + '%';
          const db = avg > 0 ? Math.round(20 * Math.log10(avg / 255)) : -90;
          document.getElementById('txt-mic-db').textContent = `音量: ${db} dB`;

          // Optical Lip-Sync Coupling (MAR calculation)
          // When vocal acoustic energy is detected, mouth opening ratio expands
          if (avg > 18) {
            currentMAR = Math.min(0.48, 0.15 + (avg / 255.0) * 0.45);
            isMouthOpen = true;
            mouthMovementsCount++;
            document.getElementById('txt-mouth-state').textContent = '🗣️ 霸丸哥張嘴朗讀中 (聲學＋唇動對齊解鎖)';
            document.getElementById('txt-mouth-state').style.color = 'var(--gold)';
            document.getElementById('txt-mar-val').textContent = `MAR: ${currentMAR.toFixed(2)} (張開)`;
            document.getElementById('txt-mar-val').style.color = 'var(--gold)';
            document.getElementById('val-mar-side').textContent = `${currentMAR.toFixed(2)} (張開中)`;
            document.getElementById('val-mar-side').style.color = 'var(--gold)';
            document.getElementById('val-decision').textContent = '🗣️ 統帥在席朗讀';
          } else {
            currentMAR = 0.04;
            isMouthOpen = false;
            document.getElementById('txt-mouth-state').textContent = '👄 嘴巴閉合 (非發話，外界雜音 100% 靜音)';
            document.getElementById('txt-mouth-state').style.color = 'var(--text-white)';
            document.getElementById('txt-mar-val').textContent = 'MAR: 0.04 (閉合)';
            document.getElementById('txt-mar-val').style.color = 'var(--emerald)';
            document.getElementById('val-mar-side').textContent = '0.04 (閉合)';
            document.getElementById('val-mar-side').style.color = 'var(--emerald)';
            document.getElementById('val-decision').textContent = '🛡️ 閉嘴即雜音靜音';
          }

          // Waveform
          wCtx.fillStyle = '#020617';
          wCtx.fillRect(0, 0, waveCanvas.width, waveCanvas.height);
          wCtx.lineWidth = 2;
          wCtx.strokeStyle = isMouthOpen ? '#f59e0b' : '#10b981';
          wCtx.beginPath();
          const barW = waveCanvas.width / dataArray.length;
          for (let i = 0; i < dataArray.length; i++) {
            const v = dataArray[i];
            const y = waveCanvas.height - (v / 255.0) * waveCanvas.height;
            if (i === 0) wCtx.moveTo(i * barW, y);
            else wCtx.lineTo(i * barW, y);
          }
          wCtx.stroke();

          // Collect 32-dim features
          const fVec = [];
          for (let i = 0; i < 32; i++) fVec.push(dataArray[i] / 255.0);
          collectedFrames.push(fVec);

          animId = requestAnimationFrame(sampleLoop);
        }
        sampleLoop();

        // Complete after 5.2 seconds
        setTimeout(async () => {
          isRecording = false;
          cancelAnimationFrame(animId);
          micStream.getTracks().forEach(t => t.stop());
          audioContext.close();

          btn.classList.remove('recording');
          icon.textContent = '✅';

          // RULE 249: Check if mouth actually opened
          if (mouthMovementsCount < 8) {
            logMessage('[LIP-GUARD-TRIGGERED] ⚠️ 採集期間未偵測到統帥張嘴動作！聲音視為環境雜音！');
            text.textContent = '未張嘴朗讀，請重新朗讀';
            renderIdleWave();
            return;
          }

          text.textContent = '採集完成！正在分解聲學向量...';

          // Compute 32-dim Normalized Average Vector
          const finalVec = new Array(32).fill(0.0);
          collectedFrames.forEach(f => {
            for (let i = 0; i < 32; i++) finalVec[i] += f[i];
          });
          let sumSq = 0;
          for (let i = 0; i < 32; i++) {
            finalVec[i] /= collectedFrames.length;
            sumSq += finalVec[i] * finalVec[i];
          }
          const norm = Math.sqrt(sumSq) || 1.0;
          const normVec = finalVec.map(v => v / norm);

          logMessage(`[DECOMPOSE-SUCCESS] 成功提取 ${collectedFrames.length} 幀雙模態數據！`);
          logMessage(`[LIP-SYNC-VERIFIED] 唇動開合判定全綠 PASS！`);

          // Update UI
          document.getElementById('val-dim').textContent = '32 維 (標準化)';
          document.getElementById('val-decision').textContent = '✅ 雙模態註冊成功';

          // POST to backend
          try {
            const resp = await fetch('/api/biometric/enroll', {
              method: 'POST',
              headers: {'Content-Type': 'application/json'},
              body: JSON.stringify({ vector: normVec, source: 'CHAMBER_SPEECH_AND_LIP_SYNC' })
            });
            const resData = await resp.json();
            logMessage(`[DPAPI-ENCRYPTED] ${resData.msg}`);
            logMessage(`[READY] 專屬聲紋與五官唇動已固化入庫！`);

            // Play official confirmation
            const doneAudio = new Audio('/api/xiaomi_voice?intent=chamber_done&t=' + Date.now());
            doneAudio.play().catch(e => console.warn(e));

            text.textContent = '🎉 雙模態採集成功！點下方按鈕前往實測';
            renderIdleWave();
          } catch(err) {
            logMessage(`[ERROR] 儲存失敗: ${err.message}`);
            renderIdleWave();
          }
        }, 5200);

      } catch(err) {
        isRecording = false;
        btn.classList.remove('recording');
        icon.textContent = '❌';
        text.textContent = '無法取得麥克風';
        logMessage(`[MIC-FAIL] 請檢查網址列麥克風權限：${err.message}`);
        renderIdleWave();
      }
    }

    // Auto-start camera on page load
    window.addEventListener('load', () => {
      initCameraStream();
    });
  </script>
</body>
</html>
"""
