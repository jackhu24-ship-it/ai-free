"""
========================================================================================
PHANToM GRID :: 官方定板展示影片第二模板 (TEMPLATE-02-DYNAMIC-HUD)
雙欄實時動態遙測與 60Hz 示波儀旗艦模板 (Two-Column Dynamic Telemetry & Oscilloscope Flagship)
========================================================================================
立憲依據：最高統帥 Jack Hu 2026-10-25 親裁定板立憲 (Rule 65 ✕ Template 02)
所屬辦公室：第三辦公室 (鋒線總裝與合規工廠) ✕ 指揮所海關總署
核心規範：
  1. 畫布解析度：2560x1440 2K QHD 滿血視口 (60 FPS, YUV420p)
  2. 雙欄幾何：左欄 55% 三階焦點卡片 + 右欄 45% 實時動態遙測 HUD 儀表板
  3. 戰情 HUD 排版：
     - 頂部大標：28px 亮青等寬 + 16px 呼吸燈 + ● 60Hz DYNAMIC 標章
     - 分區大標：24px 加粗亮白
     - 鐡灰色標籤 (.hud-lbl)：鎖定 26px (加粗 700 等寬科技字，高對比不模糊)
     - 核心參數與即時數值 (.hud-val)：32px 粗體跳動 (綠/青/金/紅白)
     - 示波儀波形儀：60Hz 即時平滑滾動 Canvas 繪製信號流
  4. 焦點卡片組：
     - 激活焦點框 [ACTIVE]：琥珀金 10px 左側邊框，標題 32px (#f59e0b)，說明 26px (#ffffff, 行高 1.4)
     - 未激活卡片：暗灰藍 10px 左側邊框，標題 30px (#94a3b8)，說明 25px (#64748b, 透明度 0.55)
  5. 底部安全避雷區：
     - 獨立青色提詞字幕框：標籤 28px 亮青黑底，字幕 38px 加粗純白，逐句鎖相
     - 統帥避雷銘牌：35px 亮白等寬大字，保留 >= 105px 避雷帶，完全免疫播放器進度條
  6. 零閃光防禦天條 (Zero-Flash Invariant)：
     - 錄影時前置緩衝 +0.40s
     - 合成時注入 -ss 0.350 物理切除 Chromium about:blank 白色載入影格，確保段落過渡 0 白格！
========================================================================================
"""

import os
import sys
import json
import subprocess
import asyncio
from playwright.async_api import async_playwright

sys.stdout.reconfigure(encoding='utf-8')

# 可依各賽事需求覆蓋之標準渲染器介面
class Template02DynamicHUDBuilder:
    def __init__(self, scenes_plan, scratch_dir, output_video_path):
        self.scenes = scenes_plan
        self.scratch_dir = scratch_dir
        self.output_video_path = output_video_path
        self.raw_video_dir = os.path.join(scratch_dir, "template02_raw_segments")
        os.makedirs(self.raw_video_dir, exist_ok=True)
        os.makedirs(os.path.dirname(output_video_path), exist_ok=True)

    def generate_html(self, sc_idx, part_idx, sc, item, hud_profile):
        subtitle_text = item["audio_text"]
        
        # 左欄卡片組
        html_items = ""
        for i, itm in enumerate(sc["items"]):
            is_active = (i == part_idx)
            if is_active:
                border_color = "#f59e0b"
                bg_style = "background: rgba(30, 41, 59, 0.95); border: 3px solid #f59e0b; box-shadow: 0 0 35px rgba(245, 158, 11, 0.45);"
                indicator = "<span style='color: #f59e0b; font-size: 32px; font-weight: 900; margin-right: 12px;'>👉 [ACTIVE]</span>"
                label_color = "#f59e0b"
                desc_color = "#ffffff"
                title_size = "32px"
                desc_size = "26px"
            else:
                border_color = "#1e293b"
                bg_style = "background: rgba(15, 23, 42, 0.45); border: 2px solid #1e293b; opacity: 0.55;"
                indicator = "<span style='color: #64748b; font-size: 26px; margin-right: 12px;'>•</span>"
                label_color = "#94a3b8"
                desc_color = "#64748b"
                title_size = "30px"
                desc_size = "25px"
                
            html_items += f"""
            <div style="{bg_style} border-left: 10px solid {border_color}; border-radius: 14px; padding: 22px 30px; margin-bottom: 14px;">
              <div style="font-size: {title_size}; font-weight: 800; color: {label_color}; margin-bottom: 6px;">
                {indicator}{itm['label']}
              </div>
              <div style="font-size: {desc_size}; color: {desc_color}; line-height: 1.4; padding-left: 48px;">
                {itm['desc']}
              </div>
            </div>
            """

        # 右欄通道組
        chan_rows = ""
        for ch in hud_profile.get("channels", []):
            active_cls = "chan-active text-gold" if ch.get("active", False) else ""
            chan_rows += f"""
            <div class="hud-chan-row">
              <span class="chan-tag {active_cls}">{ch['tag']}</span>
              <span class="chan-status {active_cls}">{ch['status']}</span>
            </div>
            """

        return f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      width: 2560px;
      height: 1440px;
      background: radial-gradient(circle at 80% 20%, #0d1e3d 0%, #050811 75%);
      color: #ffffff;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      padding: 50px 85px 35px 85px;
      overflow: hidden;
    }}
    .header {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      border-bottom: 3px solid #1e293b;
      padding-bottom: 16px;
    }}
    .badge-group {{ display: flex; gap: 18px; }}
    .badge {{
      padding: 10px 24px;
      background: rgba(0, 240, 255, 0.15);
      color: #00f0ff;
      border: 2px solid #00f0ff;
      border-radius: 8px;
      font-size: 24px;
      font-weight: 800;
      letter-spacing: 2px;
      font-family: monospace;
    }}
    .badge-gold {{
      background: rgba(245, 158, 11, 0.15);
      color: #f59e0b;
      border: 2px solid #f59e0b;
    }}
    .scene-num {{
      font-size: 32px;
      color: #94a3b8;
      font-family: monospace;
      font-weight: bold;
    }}
    
    .main-layout {{
      display: grid;
      grid-template-columns: 55% 45%;
      gap: 36px;
      margin: 14px 0;
      align-items: stretch;
      flex: 1;
    }}
    .col-left {{
      display: flex;
      flex-direction: column;
      justify-content: center;
    }}
    .tag {{
      font-size: 24px;
      color: #00f0ff;
      font-weight: 800;
      letter-spacing: 3px;
      font-family: monospace;
      margin-bottom: 6px;
    }}
    h1 {{
      font-size: 54px;
      font-weight: 900;
      letter-spacing: -1px;
      color: #ffffff;
      margin-bottom: 8px;
      line-height: 1.15;
    }}
    h2 {{
      font-size: 28px;
      color: #38bdf8;
      font-weight: 600;
      margin-bottom: 18px;
    }}

    /* 戰情 HUD 面板 */
    .hud-panel {{
      background: rgba(10, 16, 30, 0.92);
      border: 2px solid #00f0ff55;
      border-radius: 18px;
      padding: 24px 28px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      box-shadow: 0 0 40px rgba(0, 240, 255, 0.2);
      backdrop-filter: blur(12px);
    }}
    .hud-header {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-family: monospace;
      font-size: 28px;
      font-weight: 900;
      color: #00f0ff;
      border-bottom: 2px solid #1e293b;
      padding-bottom: 14px;
      letter-spacing: 1px;
    }}
    .hud-title-left {{
      display: flex;
      align-items: center;
      gap: 14px;
    }}
    .hud-dot {{
      width: 16px;
      height: 16px;
      background: #10b981;
      border-radius: 50%;
      box-shadow: 0 0 12px #10b981;
      animation: pulse 1s infinite alternate;
    }}
    @keyframes pulse {{
      0% {{ opacity: 0.4; transform: scale(0.9); }}
      100% {{ opacity: 1; transform: scale(1.15); box-shadow: 0 0 18px #10b981; }}
    }}
    .hud-live-tag {{
      font-size: 18px;
      background: rgba(16, 185, 129, 0.2);
      color: #10b981;
      border: 1px solid #10b981;
      padding: 4px 12px;
      border-radius: 6px;
      font-weight: 800;
    }}

    .hud-section {{
      margin-top: 10px;
    }}
    .hud-sec-title {{
      font-family: monospace;
      font-size: 24px;
      font-weight: 800;
      color: #cbd5e1;
      margin-bottom: 8px;
      letter-spacing: 1.5px;
      display: flex;
      justify-content: space-between;
      align-items: center;
    }}

    .hud-grid {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 10px;
    }}
    .hud-stat {{
      background: rgba(15, 23, 42, 0.85);
      border: 1px solid #334155;
      border-radius: 10px;
      padding: 10px 16px;
      display: flex;
      flex-direction: column;
    }}
    
    /* 鐡灰色標題字體：鎖定 26px 加粗 700 */
    .hud-lbl {{
      font-size: 26px;
      color: #94a3b8;
      font-family: monospace;
      font-weight: 700;
      letter-spacing: 0.5px;
    }}
    .hud-val {{
      font-size: 32px;
      font-weight: 900;
      font-family: monospace;
      margin-top: 2px;
      letter-spacing: 0.5px;
    }}
    .text-green {{ color: #10b981; }}
    .text-cyan {{ color: #00f0ff; }}
    .text-gold {{ color: #f59e0b; }}
    .text-red {{ color: #ef4444; }}
    .text-white {{ color: #f8fafc; }}

    /* 60Hz 示波波形儀 Canvas */
    .waveform-box {{
      background: rgba(15, 23, 42, 0.9);
      border: 1px solid #334155;
      border-radius: 8px;
      height: 48px;
      width: 100%;
      margin-top: 6px;
      overflow: hidden;
      position: relative;
    }}
    canvas {{
      width: 100%;
      height: 100%;
      display: block;
    }}

    .hud-channels {{
      display: flex;
      flex-direction: column;
      gap: 6px;
    }}
    .hud-chan-row {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      background: rgba(15, 23, 42, 0.85);
      border: 1px solid #334155;
      border-radius: 8px;
      padding: 10px 18px;
      font-family: monospace;
      font-size: 24px;
    }}
    .chan-tag {{
      color: #94a3b8;
      font-weight: 800;
    }}
    .chan-active {{
      color: #f59e0b;
      font-weight: 900;
    }}
    .chan-status {{
      color: #cbd5e1;
      font-weight: 700;
    }}

    .hud-footer-badge {{
      background: rgba(16, 185, 129, 0.18);
      border: 2px solid #10b981;
      border-radius: 10px;
      padding: 12px 20px;
      font-family: monospace;
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-top: 12px;
    }}
    .hud-footer-lbl {{
      font-size: 22px;
      color: #6ee7b7;
      font-weight: 700;
    }}
    .hud-footer-val {{
      font-size: 24px;
      color: #10b981;
      font-weight: 900;
    }}

    /* 底部即時提詞字幕框 */
    .subtitle-streamer {{
      background: rgba(10, 16, 30, 0.95);
      border: 2px solid #00f0ff;
      border-radius: 14px;
      padding: 16px 30px;
      margin-top: 4px;
      margin-bottom: 10px;
      display: flex;
      align-items: center;
      gap: 20px;
      box-shadow: 0 0 30px rgba(0, 240, 255, 0.3);
    }}
    .subtitle-badge {{
      background: #00f0ff;
      color: #050811;
      font-weight: 900;
      font-size: 28px;
      padding: 8px 22px;
      border-radius: 8px;
      font-family: monospace;
      white-space: nowrap;
      letter-spacing: 1px;
    }}
    .subtitle-text {{
      font-size: 38px;
      font-weight: 700;
      color: #ffffff;
      line-height: 1.35;
      letter-spacing: 0.3px;
    }}

    /* 最底端統帥避雷銘牌 */
    .footer {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      border-top: 3px solid #334155;
      padding-top: 12px;
      font-size: 35px;
      color: #ffffff;
      font-weight: 700;
      font-family: monospace;
      letter-spacing: 0.5px;
    }}
  </style>
</head>
<body>
  <div class="header">
    <div class="badge-group">
      <span class="badge">{sc.get('badge_left', 'COMPETITION MASTER')}</span>
      <span class="badge badge-gold">{sc.get('badge_right', 'CORE INNOVATION')}</span>
    </div>
    <div class="scene-num">0{sc_idx+1} / 0{len(self.scenes)}</div>
  </div>

  <div class="main-layout">
    <!-- 左欄：故事焦點卡片組 -->
    <div class="col-left">
      <div class="tag">{sc.get('tag', 'STAGE')} ➔ STEP {part_idx+1}/3</div>
      <h1>{sc['title']}</h1>
      <h2>{sc['subtitle']}</h2>
      <div class="items-container">
        {html_items}
      </div>
    </div>

    <!-- 右欄：實時動態遙測戰情 HUD -->
    <div class="col-right">
      <div class="hud-panel">
        <div class="hud-header">
          <div class="hud-title-left">
            <span class="hud-dot"></span>
            <span>LIVE SYSTEM TELEMETRY</span>
          </div>
          <span class="hud-live-tag">● 60Hz DYNAMIC</span>
        </div>
        
        <div class="hud-section">
          <div class="hud-sec-title">
            <span>{hud_profile.get('sec1_title', '🥽 HARDWARE TELEMETRY')}</span>
            <span style="font-size: 18px; color: #00f0ff;" id="hud-clock">00:00.00</span>
          </div>
          <div class="hud-grid">
            <div class="hud-stat">
              <span class="hud-lbl">{hud_profile.get('stat1_lbl', 'Primary FPS')}</span>
              <span class="hud-val text-green" id="val-fps">{hud_profile.get('fps_base', 90.0)} FPS</span>
            </div>
            <div class="hud-stat">
              <span class="hud-lbl">{hud_profile.get('stat2_lbl', 'Pipeline Latency')}</span>
              <span class="hud-val text-cyan" id="val-lat">{hud_profile.get('lat_base', 0.98)} ms</span>
            </div>
            <div class="hud-stat">
              <span class="hud-lbl">{hud_profile.get('stat3_lbl', 'Stability Index')}</span>
              <span class="hud-val text-gold">{hud_profile.get('stability', '1.35x Converged')}</span>
            </div>
            <div class="hud-stat">
              <span class="hud-lbl">{hud_profile.get('stat4_lbl', 'Operating Mode')}</span>
              <span class="hud-val text-white">{hud_profile.get('mode', 'REALTIME')}</span>
            </div>
          </div>
          
          <!-- 實時動態示波波形儀 -->
          <div class="waveform-box">
            <canvas id="telemetryCanvas" width="800" height="48"></canvas>
          </div>
        </div>

        <div class="hud-section">
          <div class="hud-sec-title">{hud_profile.get('sec2_title', '🛡️ ASIL-D FUNCTIONAL SAFETY BOUNDARY')}</div>
          <div class="hud-grid">
            <div class="hud-stat">
              <span class="hud-lbl">Ceiling Limit</span>
              <span class="hud-val text-red">50.0 GB ESTOP</span>
            </div>
            <div class="hud-stat">
              <span class="hud-lbl">Active Volatile Memory</span>
              <span class="hud-val text-green" id="val-vram">{hud_profile.get('vram_base', 1.42):.2f} GB</span>
            </div>
            <div class="hud-stat" style="grid-column: span 2;">
              <span class="hud-lbl">2-Pass Bitwise ZDR Residue</span>
              <span class="hud-val text-green">0.000000 MB</span>
            </div>
          </div>
        </div>

        <div class="hud-section">
          <div class="hud-sec-title">{hud_profile.get('sec3_title', '🦾 DRIVER CHANNELS')}</div>
          <div class="hud-channels">
            {chan_rows}
          </div>
        </div>

        <div class="hud-footer-badge">
          <span class="hud-footer-lbl">OFFICIAL VERIFICATION GATE:</span>
          <span class="hud-footer-val">{hud_profile.get('official_gate', 'PRODUCTIVITY TRACK')} [✅ VERIFIED]</span>
        </div>
      </div>
    </div>
  </div>

  <!-- 底部即時提詞字幕框 -->
  <div class="subtitle-streamer">
    <span class="subtitle-badge">🎙️ NARRATION</span>
    <span class="subtitle-text">"{subtitle_text}"</span>
  </div>

  <!-- 最底端統帥避雷銘牌 -->
  <div class="footer">
    <span>Solo HITL Architect: Jack Hu (jackhu24@gmail.com)</span>
    <span>Rule 65 Hollywood Dynamic Follow Teleprompter (Template 02)</span>
  </div>

  <script>
    const fpsElem = document.getElementById('val-fps');
    const latElem = document.getElementById('val-lat');
    const vramElem = document.getElementById('val-vram');
    const clockElem = document.getElementById('hud-clock');
    
    const startTime = Date.now();
    const fpsBase = {hud_profile.get('fps_base', 90.0)};
    const fpsAmp = {hud_profile.get('fps_amp', 0.3)};
    const latBase = {hud_profile.get('lat_base', 0.98)};
    const latAmp = {hud_profile.get('lat_amp', 0.03)};
    const vramBase = {hud_profile.get('vram_base', 1.42)};

    const canvas = document.getElementById('telemetryCanvas');
    const ctx = canvas.getContext('2d');
    const history = new Array(100).fill(24);

    function updateTelemetry() {{
      const elapsed = (Date.now() - startTime) / 1000;
      
      const ms = Math.floor((elapsed % 1) * 100).toString().padStart(2, '0');
      const sec = Math.floor(elapsed % 60).toString().padStart(2, '0');
      const min = Math.floor(elapsed / 60).toString().padStart(2, '0');
      if (clockElem) clockElem.textContent = `${{min}}:${{sec}}.${{ms}}`;

      if (fpsElem) {{
        const fps = (fpsBase + Math.sin(elapsed * 8) * fpsAmp + (Math.random() - 0.5) * 0.15).toFixed(1);
        fpsElem.textContent = `${{fps}} FPS`;
      }}

      if (latElem) {{
        const lat = (latBase + Math.cos(elapsed * 6) * latAmp + (Math.random() - 0.5) * 0.02).toFixed(2);
        latElem.textContent = `${{lat}} ms`;
      }}

      if (vramElem) {{
        const vram = (vramBase + (Math.sin(elapsed * 2) > 0.5 ? 0.01 : 0.00)).toFixed(2);
        vramElem.textContent = `${{vram}} GB`;
      }}

      history.shift();
      const waveVal = 24 + Math.sin(elapsed * 12) * 14 + (Math.random() - 0.5) * 8;
      history.push(waveVal);

      ctx.clearRect(0, 0, canvas.width, canvas.height);
      ctx.strokeStyle = '#1e293b';
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(0, 24); ctx.lineTo(canvas.width, 24);
      ctx.stroke();

      ctx.strokeStyle = '#00f0ff';
      ctx.lineWidth = 2.5;
      ctx.beginPath();
      const step = canvas.width / (history.length - 1);
      for (let i = 0; i < history.length; i++) {{
        const x = i * step;
        const y = history[i];
        if (i === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      }}
      ctx.stroke();

      requestAnimationFrame(updateTelemetry);
    }}
    requestAnimationFrame(updateTelemetry);
  </script>
</body>
</html>
"""

    async def build(self):
        print("\n=======================================================")
        print("🎬 TEMPLATE-02-DYNAMIC-HUD :: PIPELINE EXECUTION START")
        print("=======================================================")
        
        # 1. 音訊探活與時間軸裝配
        for sc in self.scenes:
            for idx, item in enumerate(sc["items"]):
                audio_f = item["audio_file"]
                probe_cmd = [
                    "ffprobe", "-v", "error", "-show_entries", "format=duration",
                    "-of", "default=noprint_wrappers=1:nokey=1", audio_f
                ]
                res = subprocess.run(probe_cmd, capture_output=True, text=True, check=True)
                dur = float(res.stdout.strip())
                item["record_duration"] = dur + 0.35

        # 2. 逐段滿版錄製與零閃光裁切
        segment_mp4s = []
        for sc_idx, sc in enumerate(self.scenes):
            hud_profile = sc.get("telemetry_profile", {})
            for part_idx in range(len(sc["items"])):
                itm = sc["items"][part_idx]
                seg_id = f"{sc.get('id', f'scene_{sc_idx+1:02d}')}_part{part_idx+1}"
                html_code = self.generate_html(sc_idx, part_idx, sc, itm, hud_profile)
                html_path = os.path.join(self.scratch_dir, f"{seg_id}.html")
                with open(html_path, "w", encoding="utf-8") as f:
                    f.write(html_code)

                seg_dir = os.path.join(self.raw_video_dir, seg_id)
                os.makedirs(seg_dir, exist_ok=True)
                
                # Playwright 錄影 (強制 2560x1440 雙重鎖定 + 0.40s 緩衝)
                record_time = itm["record_duration"] + 0.40
                print(f"  [Recording] {seg_id} -> {record_time:.2f}s...")
                async with async_playwright() as p:
                    browser = await p.chromium.launch()
                    context = await browser.new_context(
                        viewport={"width": 2560, "height": 1440},
                        record_video_dir=seg_dir,
                        record_video_size={"width": 2560, "height": 1440}
                    )
                    page = await context.new_page()
                    await page.set_viewport_size({"width": 2560, "height": 1440})
                    await page.goto(f"file:///{html_path.replace(chr(92), '/')}")
                    await asyncio.sleep(record_time)
                    await page.close()
                    await context.close()
                    await browser.close()

                webms = [f for f in os.listdir(seg_dir) if f.endswith(".webm")]
                raw_webm = os.path.join(seg_dir, webms[0])
                seg_mp4 = os.path.join(self.scratch_dir, f"{seg_id}.mp4")

                # FFmpeg 注入 -ss 0.350 物理切除純白載入幀
                mux_cmd = [
                    "ffmpeg", "-y",
                    "-ss", "0.350",
                    "-i", raw_webm,
                    "-i", itm["audio_file"],
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "60",
                    "-c:a", "aac", "-b:a", "192k",
                    "-t", str(itm["record_duration"]),
                    seg_mp4
                ]
                subprocess.run(mux_cmd, check=True, capture_output=True)
                segment_mp4s.append(seg_mp4)
                print(f"  [Ready] {seg_mp4}")

        # 3. 無損合併為最終母帶
        concat_txt = os.path.join(self.scratch_dir, "concat_template02.txt")
        with open(concat_txt, "w", encoding="utf-8") as f:
            for s in segment_mp4s:
                f.write(f"file '{s.replace(chr(92), '/')}'\n")

        subprocess.run([
            "ffmpeg", "-y",
            "-f", "concat", "-safe", "0",
            "-i", concat_txt,
            "-c", "copy",
            self.output_video_path
        ], check=True)

        print("\n=======================================================")
        print(f"✅ TEMPLATE 02 MASTER VIDEO COMPILED: {self.output_video_path}")
        print("=======================================================\n")
