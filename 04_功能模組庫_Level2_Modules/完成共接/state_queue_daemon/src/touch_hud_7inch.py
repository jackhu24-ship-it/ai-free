"""
PHANToM Grid - PG-MOD-39-SS-TIER: 7-Inch Touch Sovereign HUD (/hud)
Full Integrated Edition with:
1. MOD_TYPOGRAPHY_BRIDGE (compact_7inch: H1=22px, Body=16px, 0px indent, 12px gap)
2. TEMPLATE-02-DYNAMIC-HUD (55% Left Action Column / 45% Right Live Telemetry)
3. ShakeFix-Inspired 5-Stage ER Progress Pills & Giant 'HUMAN TOUCHES: 0' Counter
4. Zero-Dependency Web Speech TTS Voice Alerting for Hands-Free Hardware Debugging
5. SEC-3.4.48 Sovereign HITL Boundary (8% Commander Approve/Reject Hard Gate)
6. Zero-Cost-First Cascade Telemetry (Tier 1 $0 Free/Local vs Tier 3 Paid Cloud)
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
    --font-mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; -webkit-tap-highlight-color: transparent; }
  body {
    background: var(--bg);
    color: var(--ink);
    font-family: "Helvetica Neue", Arial, "PingFang TC", "Microsoft JhengHei", sans-serif;
    padding: 12px;
    min-height: 100vh;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  /* Top Bar */
  .topbar {
    background: var(--panel);
    border: 1.5px solid var(--border);
    padding: 10px 14px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 10px;
  }
  .topbar h1 { font-size: 20px; font-weight: 900; letter-spacing: 0.4px; }

  /* Xiaomi Commander Voice & Avatar Console */
  .xiaomi-brand {
    display: flex;
    align-items: center;
    gap: 12px;
    min-width: 0;
  }
  .xiaomi-avatar-wrap {
    position: relative;
    width: 54px;
    height: 54px;
    border-radius: 50%;
    cursor: pointer;
    flex-shrink: 0;
    transition: transform 0.15s ease;
  }
  .xiaomi-avatar-wrap:active {
    transform: scale(0.92);
  }
  .xiaomi-avatar-img {
    width: 54px;
    height: 54px;
    border-radius: 50%;
    border: 2px solid var(--cyan);
    object-fit: cover;
    display: block;
    box-shadow: 0 0 10px rgba(56, 189, 248, 0.4);
    transition: all 0.25s ease;
  }
  .xiaomi-avatar-wrap.speaking .xiaomi-avatar-img {
    border-color: var(--emerald);
    box-shadow: 0 0 18px var(--emerald), 0 0 30px rgba(56, 189, 248, 0.6);
    animation: xiaomiBreathing 1.2s infinite ease-in-out;
  }
  @keyframes xiaomiBreathing {
    0% { transform: scale(1); box-shadow: 0 0 10px var(--emerald); }
    50% { transform: scale(1.08); box-shadow: 0 0 24px var(--cyan), 0 0 35px var(--emerald); }
    100% { transform: scale(1); box-shadow: 0 0 10px var(--emerald); }
  }
  .status-dot-avatar {
    position: absolute;
    bottom: 2px;
    right: 2px;
    width: 13px;
    height: 13px;
    border-radius: 50%;
    background: var(--emerald);
    border: 2px solid var(--panel);
  }
  .status-dot-avatar.speaking {
    background: var(--cyan);
    box-shadow: 0 0 8px var(--cyan);
  }
  .xiaomi-meta {
    display: flex;
    flex-direction: column;
    gap: 4px;
    min-width: 0;
  }
  .xiaomi-title-row {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
  }
  .xiaomi-badge {
    font-size: 12px;
    font-weight: 800;
    padding: 2px 8px;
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
    padding: 4px 10px;
    display: flex;
    align-items: center;
    gap: 6px;
    max-width: 520px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    cursor: pointer;
  }
  .pill-group { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }
  .pill {
    font-size: 13px; font-weight: 800; padding: 4px 10px;
    border: 1px solid var(--emerald); color: var(--emerald); background: rgba(16,185,129,0.12);
  }
  .pill.warn { border-color: var(--amber); color: var(--amber); background: rgba(245,158,11,0.14); }
  .voice-toggle {
    font-size: 13px; font-weight: 800; padding: 5px 10px; cursor: pointer;
    border: 1px solid var(--cyan); color: var(--cyan); background: rgba(56,189,248,0.12);
  }
  .voice-toggle.muted { border-color: var(--muted); color: var(--muted); background: transparent; }

  /* ER Board Progress Pills & Giant HUMAN TOUCHES: 0 Counter */
  .er-bar {
    background: var(--panel);
    border: 1.5px solid var(--border);
    padding: 8px 14px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px;
  }
  .er-stages {
    display: flex;
    gap: 6px;
    flex-wrap: wrap;
  }
  .er-step {
    font-family: var(--font-mono);
    font-size: 13px;
    font-weight: 800;
    padding: 5px 9px;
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
  }
  .er-step.blocked {
    background: var(--amber);
    border-color: var(--amber);
    color: #070B14;
  }
  .human-counter {
    font-family: var(--font-mono);
    font-size: 20px;
    font-weight: 900;
    color: var(--emerald);
    letter-spacing: 0.5px;
  }
  .human-counter.intervened { color: var(--amber); }

  /* Main Split: 55% Left Touch Control / 45% Right Telemetry */
  .grid-main {
    flex: 1;
    display: grid;
    grid-template-columns: 55fr 45fr;
    gap: 12px;
  }
  @media (max-width: 720px) {
    .grid-main { grid-template-columns: 1fr; }
  }

  .card {
    background: var(--panel);
    border: 1.5px solid var(--border);
    padding: 14px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 12px;
  }
  .card h2 {
    font-size: 18px; font-weight: 800; color: var(--cyan);
    border-bottom: 1px solid var(--border); padding-bottom: 8px;
  }

  /* Touch-Friendly 54px Tall Buttons */
  .btn {
    width: 100%;
    min-height: 54px;
    border: none;
    font-size: 17px;
    font-weight: 900;
    cursor: pointer;
    padding: 10px 14px;
    color: #070B14;
    background: var(--cyan);
    transition: transform 0.08s ease;
  }
  .btn:active { transform: scale(0.98); }
  .btn-secondary { background: #26324B; color: #FFFFFF; border: 1px solid var(--border); }
  .btn-approve { background: var(--emerald); color: #04130D; }
  .btn-reject { background: var(--crimson); color: #FFFFFF; }
  .btn-row { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }

  .hitl-box {
    border: 2px solid var(--amber);
    background: rgba(245, 158, 11, 0.10);
    padding: 12px;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }
  .hitl-box.clear { border-color: var(--border); background: rgba(11, 15, 25, 0.6); }
  .txt { font-size: 16px; line-height: 1.5; color: var(--ink); }
  .muted { font-size: 14px; color: var(--muted); line-height: 1.4; }

  /* Right Column Telemetry Rows */
  .stat-row {
    display: flex; justify-content: space-between; align-items: center;
    padding: 8px 10px; background: rgba(11, 15, 25, 0.75); border: 1px solid var(--border);
    font-size: 16px; font-weight: 700;
  }
  .mono-val { font-family: var(--font-mono); }
  .dot { display: inline-block; width: 10px; height: 10px; border-radius: 50%; margin-right: 8px; background: var(--emerald); }
  .dot.off { background: var(--crimson); }

  .zdr-footer {
    background: rgba(16, 185, 129, 0.14);
    border: 1.5px solid var(--emerald);
    color: var(--emerald);
    padding: 10px 12px;
    font-size: 15px;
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
        </div>
        <div class="xiaomi-speech-bubble" id="xiaomi-speech" onclick="xiaomiGreeting()" title="點擊播報戰情">
          <span style="color:var(--cyan);font-weight:900;">💬 小米：</span>
          <span id="speech-text">「統帥好！小米戰情座艙已就緒，隨時為哥播報！」</span>
        </div>
      </div>
    </div>

    <div class="pill-group">
      <button id="voice-btn" class="voice-toggle" onclick="toggleVoice()">🔊 語音播報: 開啟</button>
      <span class="pill" id="tier-badge">TIER-1: $0 FREE/LOCAL</span>
      <span class="pill warn" id="hitl-badge">8% 閘門: 待命</span>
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

  <!-- MAIN 55% / 45% SPLIT -->
  <div class="grid-main">
    <!-- LEFT 55%: TOUCH ACTIONS & 8% SOVEREIGN HITL GATE -->
    <div class="card">
      <div>
        <h2>01 // 觸控點火與 8% 主權核准閘門</h2>
        <div style="margin-top:12px;display:flex;flex-direction:column;gap:12px;">
          <button class="btn" onclick="igniteNominalTask()">▶ 一鍵點火：執行 Tier-1 零成本自主工序</button>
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

    <!-- RIGHT 45%: TRI-BRAIN PULSE & ZERO-COST TELEMETRY -->
    <div class="card">
      <div style="display:flex;flex-direction:column;gap:10px;">
        <h2>02 // 三腦即時脈搏與成本守衛</h2>
        <div class="stat-row">
          <span><span class="dot" id="dot-rust"></span>RUST 微內核 (:9090)</span>
          <span class="mono-val" id="val-rust">1.18 us</span>
        </div>
        <div class="stat-row">
          <span><span class="dot" id="dot-ollama"></span>OLLAMA 私有腦 (:11434)</span>
          <span class="mono-val" id="val-ollama">ONLINE</span>
        </div>
        <div class="stat-row">
          <span><span class="dot" id="dot-cloud"></span>FREE/PAID CLOUD</span>
          <span class="mono-val" id="val-cloud">SSOT SYNCED</span>
        </div>
        <div class="stat-row">
          <span>VRAM 安全水位 (50GB 紅線)</span>
          <span class="mono-val" id="val-vram" style="color:var(--cyan);">16.4 / 50.0 GB</span>
        </div>
        <div class="stat-row">
          <span>今日 Paid Cloud 呼叫</span>
          <span class="mono-val" id="val-cost" style="color:var(--emerald);">0 / 20 次 ($0)</span>
        </div>
        <div class="stat-row">
          <span>🧠 認知記憶庫 (Pre-ZDR 暫存)</span>
          <span class="mono-val" id="val-cog-mem" style="color:var(--amber);">0 筆累積智慧</span>
        </div>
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
  let voiceEnabled = true;
  let humanTouches = 0;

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
      if ('speechSynthesis' in window) window.speechSynthesis.cancel();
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

  function speakAlert(text) {
    if (!voiceEnabled) return;
    setXiaomiSpeaking(true, text);
    if (!('speechSynthesis' in window)) {
      setTimeout(() => setXiaomiSpeaking(false), 3000);
      return;
    }
    window.speechSynthesis.cancel();
    const utter = new SpeechSynthesisUtterance(text);
    utter.lang = 'zh-TW';
    utter.rate = 1.08;
    utter.onend = () => setXiaomiSpeaking(false);
    utter.onerror = () => setXiaomiSpeaking(false);
    window.speechSynthesis.speak(utter);
  }

  function xiaomiGreeting() {
    fetch('/api/hud_status').then(r => r.json()).then(data => {
      const c = data.cognitive_memories_total || 0;
      speakAlert(`報告最高統帥！小米已為哥暫存累積了 ${c} 筆認知經驗智慧，全艦指標正常，請哥放心休整！`);
    }).catch(() => {
      speakAlert('報告最高統帥！秘書長小米在此駐守，全艦指標正常，哥辛苦了，請放心休整！');
    });
  }

  function setErBoardState(mode) {
    const steps = ['er-1', 'er-2', 'er-3', 'er-4', 'er-5'];
    steps.forEach(id => {
      const el = document.getElementById(id);
      el.className = 'er-step';
    });

    if (mode === 'AUTONOMOUS_SEALED') {
      steps.forEach(id => document.getElementById(id).classList.add('done'));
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

      document.getElementById('val-ollama').textContent = data.ollama_online ? 'ONLINE' : 'STANDBY';
      document.getElementById('dot-ollama').className = data.ollama_online ? 'dot' : 'dot off';
      document.getElementById('val-vram').textContent = `${data.vram_gb.toFixed(1)} / 50.0 GB`;
      document.getElementById('val-cost').textContent = `${data.paid_calls_today} / ${data.daily_paid_cap} 次 (${data.paid_calls_today === 0 ? '$0' : 'PAID'})`;

      if (data.cognitive_memories_total !== undefined) {
        document.getElementById('val-cog-mem').textContent = `${data.cognitive_memories_total} 筆累積智慧`;
      }

      if (data.last_worm) {
        document.getElementById('zdr-banner').textContent = `ZDR 0.00 MB 物理清零 | ${data.last_worm}`;
      }

      // 監聽 Arduino 5V 感測器斷線 / 短路硬體告警並自動語音播報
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
            speakAlert(`警告！五伏特感測器斷線或對地短路，目前電壓 ${hw.voltage_v} 伏特，已啟動一點三五倍安全阻尼。`);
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

  setInterval(refreshHud, 1000);
  refreshHud();
</script>
</body>
</html>
"""
