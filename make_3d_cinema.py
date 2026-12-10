 # -*- coding: utf-8 -*-
"""
PHANToM GRID :: Instant 3D Cinema Studio Generator
Forces clean overwrite for BOTH cinema_studio.html and run_3d_cinema.bat.
"""
from pathlib import Path

BASE_DIR = Path(r"G:\我的雲端硬碟\260803_opencode")
HTML_PATH = BASE_DIR / "cinema_studio.html"
BAT_PATH = BASE_DIR / "run_3d_cinema.bat"

HTML_CONTENT = """<!DOCTYPE html>
<html lang="zh-TW">
<head>
  <meta charset="UTF-8">
  <title>PHANToM GRID :: Web 3D Cinema Studio</title>
  <style>
    body { margin: 0; overflow: hidden; background: #000; font-family: monospace; }
    #ui {
      position: absolute; top: 25px; left: 25px; z-index: 10;
      color: #00E5FF; background: rgba(0,0,0,0.85); padding: 18px 24px;
      border: 1px solid #00E5FF; border-radius: 8px; box-shadow: 0 0 20px rgba(0,229,255,0.3);
    }
    button {
      background: #00E5FF; color: #000; border: none; padding: 10px 20px;
      font-weight: bold; cursor: pointer; margin-top: 12px; border-radius: 4px; font-size: 14px;
      transition: 0.2s;
    }
    button:hover { background: #F59E0B; box-shadow: 0 0 15px #F59E0B; }
    #letterbox-top, #letterbox-bottom {
      position: absolute; left: 0; width: 100%; height: 9vh;
      background: #000; z-index: 5; pointer-events: none;
    }
    #letterbox-top { top: 0; }
    #letterbox-bottom { bottom: 0; }
  </style>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
</head>
<body>
  <div id="letterbox-top"></div>
  <div id="letterbox-bottom"></div>
  <div id="ui">
    <div style="font-size: 18px; font-weight: bold; color: #FFF;">🎬 PHANToM WEB 3D CINEMA STUDIO</div>
    <div style="color: #AAA; margin-top: 4px;">導演總指揮：🎖️ 最高統帥 Jack Hu</div>
    <div style="color: #AAA;">代工渲染：👩‍💼 小米 ✕ 小小米 (全自動渲染引擎)</div>
    <div id="status" style="color: #F59E0B; margin-top: 8px; font-weight: bold;">狀態：電影運鏡推軌中...</div>
    <button onclick="toggleRecord()" id="rec-btn">⏺️ 一鍵渲染並錄製 10 秒成片</button>
  </div>
  <canvas id="cinema-canvas"></canvas>
  <script>
    const canvas = document.getElementById('cinema-canvas');
    const scene = new THREE.Scene();
    scene.fog = new THREE.FogExp2(0x030308, 0.035);
    const camera = new THREE.PerspectiveCamera(45, window.innerWidth / window.innerHeight, 0.1, 1000);
    const renderer = new THREE.WebGLRenderer({ canvas: canvas, antialias: true });
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.setPixelRatio(window.devicePixelRatio);
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    
    // 科幻立體核心
    const coreGeo = new THREE.IcosahedronGeometry(2.2, 2);
    const coreMat = new THREE.MeshStandardMaterial({ color: 0x00E5FF, wireframe: true, emissive: 0x004466 });
    const core = new THREE.Mesh(coreGeo, coreMat);
    scene.add(core);
    
    // 金色內部晶核
    const innerGeo = new THREE.SphereGeometry(1.2, 16, 16);
    const innerMat = new THREE.MeshBasicMaterial({ color: 0xF59E0B, wireframe: true });
    const inner = new THREE.Mesh(innerGeo, innerMat);
    scene.add(inner);
    
    // 空間星雲粒子
    const starGeo = new THREE.BufferGeometry();
    const starPos = new Float32Array(2000 * 3);
    for(let i=0; i<2000*3; i++) starPos[i] = (Math.random() - 0.5) * 90;
    starGeo.setAttribute('position', new THREE.BufferAttribute(starPos, 3));
    const starMat = new THREE.PointsMaterial({ color: 0x7788aa, size: 0.12 });
    scene.add(new THREE.Points(starGeo, starMat));
    
    // 電影布光
    const mainLight = new THREE.DirectionalLight(0x00e5ff, 2.8);
    mainLight.position.set(6, 12, 6);
    scene.add(mainLight);
    const rimLight = new THREE.PointLight(0xf59e0b, 5.0, 35);
    rimLight.position.set(-6, -3, -6);
    scene.add(rimLight);
    
    let clock = new THREE.Clock();
    function animate() {
      requestAnimationFrame(animate);
      const t = clock.getElapsedTime();
      core.rotation.y = t * 0.25;
      core.rotation.x = t * 0.12;
      inner.rotation.y = -t * 0.4;
      camera.position.x = Math.sin(t * 0.35) * 11;
      camera.position.z = Math.cos(t * 0.35) * 11;
      camera.position.y = 2.8 + Math.sin(t * 0.25) * 2.2;
      camera.lookAt(0, 0, 0);
      renderer.render(scene, camera);
    }
    animate();
    
    let mediaRecorder, recordedChunks = [], isRecording = false;
    function toggleRecord() {
      const btn = document.getElementById('rec-btn');
      const status = document.getElementById('status');
      if (!isRecording) {
        const stream = canvas.captureStream(60);
        mediaRecorder = new MediaRecorder(stream, { mimeType: 'video/webm; codecs=vp9' });
        recordedChunks = [];
        mediaRecorder.ondataavailable = (e) => { if (e.data.size > 0) recordedChunks.push(e.data); };
        mediaRecorder.onstop = saveVideo;
        mediaRecorder.start();
        isRecording = true;
        btn.innerText = "⏹️ 錄製中... (10 秒後自動導出)";
        status.innerText = "狀態：正在以 60 FPS 逐格捕捉電影串流...";
        setTimeout(() => {
          if (isRecording) {
            mediaRecorder.stop();
            isRecording = false;
            btn.innerText = "⏺️ 一鍵渲染並錄製 10 秒成片";
            status.innerText = "狀態：錄製完畢！已自動下載無水印電影片段！";
          }
        }, 10000);
      }
    }
    function saveVideo() {
      const blob = new Blob(recordedChunks, { type: 'video/webm' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = "PHANToM_Cinema_Shot_01.webm";
      a.click();
      URL.revokeObjectURL(url);
    }
    window.addEventListener('resize', () => {
      camera.aspect = window.innerWidth / window.innerHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(window.innerWidth, window.innerHeight);
    });
  </script>
</body>
</html>
"""

# 1. 強制寫入 HTML
HTML_PATH.write_text(HTML_CONTENT, encoding="utf-8")
print(f"[✔] Clean Cinema Studio HTML written: {HTML_PATH}")

# 2. 強制覆寫 BAT (純淨無轉義，使用 Windows start 指令秒開 HTML)
BAT_CONTENT = (
    "@echo off\r\n"
    "chcp 65001 >nul\r\n"
    "echo [*] Launching PHANToM 3D Cinema Studio in browser...\r\n"
    f'start "" "{HTML_PATH}"\r\n'
    "exit\r\n"
)
BAT_PATH.write_text(BAT_CONTENT, encoding="utf-8")
print(f"[✔] Pure non-crashing BAT written: {BAT_PATH}")
print("[✔] BOTH FILES SYNCHRONIZED SUCCESSFULLY!")