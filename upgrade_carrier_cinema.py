 # -*- coding: utf-8 -*-
"""
PHANToM GRID :: CVN-01 Cinema Movie - "Hologram Avatar Deck Director"
Combines Heavy Metallic Carrier with 3-Meter Holographic Xiaomi Guidance Avatar.
Strictly complies with Statute §3.4.44 and §3.4.37 File-First Standard.
"""
from pathlib import Path

BASE_DIR = Path(r"G:\我的雲端硬碟\260803_opencode")
HTML_PATH = BASE_DIR / "cinema_studio.html"

HTML_CONTENT = """<!DOCTYPE html>
<html lang="zh-TW">
<head>
  <meta charset="UTF-8">
  <title>PHANToM GRID :: CVN-01 Hologram Deck Director</title>
  <style>
    body { margin: 0; overflow: hidden; background: #000; font-family: monospace; }
    #ui {
      position: absolute; top: 25px; left: 25px; z-index: 10;
      color: #00E5FF; background: rgba(5,10,20,0.92); padding: 18px 24px;
      border: 1px solid #00E5FF; border-radius: 8px; box-shadow: 0 0 30px rgba(0,229,255,0.45);
    }
    button {
      background: #00E5FF; color: #000; border: none; padding: 10px 22px;
      font-weight: bold; cursor: pointer; margin-top: 12px; border-radius: 4px; font-size: 14px;
      transition: 0.25s;
    }
    button:hover { background: #F59E0B; box-shadow: 0 0 20px #F59E0B; }
    #letterbox-top, #letterbox-bottom {
      position: absolute; left: 0; width: 100%; height: 9.5vh;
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
    <div style="font-size: 18px; font-weight: bold; color: #FFF;">🚢 CVN-01 HOLOGRAM DECK COMMAND</div>
    <div style="color: #AAA; margin-top: 4px;">最高統帥：🎖️ 霸丸總指揮官 Jack Hu</div>
    <div style="color: #00E5FF;">人物構圖：3米甲板全息小米 (Hologram Xiaomi) 戰機引導</div>
    <div id="status" style="color: #F59E0B; margin-top: 8px; font-weight: bold;">狀態：全息投影同步中...</div>
    <button onclick="toggleRecord()" id="rec-btn">⏺️ 一鍵渲染並錄製 10 秒全息大片</button>
  </div>
  <canvas id="cinema-canvas"></canvas>
  <script>
    const canvas = document.getElementById('cinema-canvas');
    const scene = new THREE.Scene();
    scene.fog = new THREE.FogExp2(0x010408, 0.02);
    const camera = new THREE.PerspectiveCamera(45, window.innerWidth / window.innerHeight, 0.1, 1000);
    const renderer = new THREE.WebGLRenderer({ canvas: canvas, antialias: true });
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.setPixelRatio(window.devicePixelRatio);
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.2;

    // 1. 航母母體與鋼鐵裝甲
    const carrier = new THREE.Group();
    const armorMat = new THREE.MeshStandardMaterial({ color: 0x1e293b, metalness: 0.88, roughness: 0.22 });
    const darkMetalMat = new THREE.MeshStandardMaterial({ color: 0x0f172a, metalness: 0.95, roughness: 0.15 });

    const hullGeo = new THREE.BoxGeometry(6.5, 0.9, 24);
    const hull = new THREE.Mesh(hullGeo, armorMat);
    carrier.add(hull);

    const bowGeo = new THREE.ConeGeometry(3.25, 5, 4);
    const bow = new THREE.Mesh(bowGeo, darkMetalMat);
    bow.rotation.y = Math.PI / 4;
    bow.rotation.x = -Math.PI / 2;
    bow.position.set(0, 0, -14.5);
    carrier.add(bow);

    const deckGeo = new THREE.PlaneGeometry(5.8, 23);
    const deck = new THREE.Mesh(deckGeo, new THREE.MeshStandardMaterial({ color: 0x0a101d, metalness: 0.7, roughness: 0.4 }));
    deck.rotation.x = -Math.PI / 2;
    deck.position.y = 0.46;
    carrier.add(deck);

    const lineGeo = new THREE.PlaneGeometry(0.35, 22);
    const line = new THREE.Mesh(lineGeo, new THREE.MeshBasicMaterial({ color: 0x00E5FF }));
    line.rotation.x = -Math.PI / 2;
    line.position.set(-0.8, 0.47, 0);
    carrier.add(line);

    // 艦橋島
    const island = new THREE.Mesh(new THREE.BoxGeometry(1.6, 2.6, 4.5), darkMetalMat);
    island.position.set(2.4, 1.6, -2);
    carrier.add(island);

    // 推進器
    const engL = new THREE.Mesh(new THREE.CylinderGeometry(0.9, 1.1, 3.5, 16), darkMetalMat);
    engL.rotation.x = Math.PI / 2;
    engL.position.set(-2, 0, 12);
    carrier.add(engL);
    const engR = engL.clone();
    engR.position.set(2, 0, 12);
    carrier.add(engR);

    // 2. 甲板 3 米高全息投影底盤與人物 (Hologram Xiaomi Avatar)
    const holoGroup = new THREE.Group();
    holoGroup.position.set(0, 0.5, -6); // 位於前向甲板引導核心位

    // 全息投影底盤光圈
    const padGeo = new THREE.CylinderGeometry(1.6, 1.8, 0.15, 32);
    const padMat = new THREE.MeshBasicMaterial({ color: 0x00E5FF, wireframe: true });
    const pad = new THREE.Mesh(padGeo, padMat);
    holoGroup.add(pad);

    // 向上全息光柱束
    const beamGeo = new THREE.CylinderGeometry(1.4, 1.6, 4.2, 32, 1, true);
    const beamMat = new THREE.MeshBasicMaterial({
      color: 0x00E5FF, transparent: true, opacity: 0.18, side: THREE.DoubleSide
    });
    const beam = new THREE.Mesh(beamGeo, beamMat);
    beam.position.y = 2.1;
    holoGroup.add(beam);

    // === 全息小米人物本體 (科幻流線女官輪廓) ===
    const holoAvatar = new THREE.Group();
    const holoMat = new THREE.MeshBasicMaterial({
      color: 0x38bdf8, wireframe: true, transparent: true, opacity: 0.75
    });
    const glowMat = new THREE.MeshBasicMaterial({
      color: 0x00E5FF, transparent: true, opacity: 0.45
    });

    // 頭部與科技髮簪
    const head = new THREE.Mesh(new THREE.SphereGeometry(0.32, 16, 16), holoMat);
    head.position.y = 3.2;
    holoAvatar.add(head);

    // 上身指揮護甲
    const torso = new THREE.Mesh(new THREE.ConeGeometry(0.38, 1.0, 8), holoMat);
    torso.rotation.x = Math.PI;
    torso.position.y = 2.5;
    holoAvatar.add(torso);

    // 下身流光指揮長袍/裙身
    const dress = new THREE.Mesh(new THREE.ConeGeometry(0.65, 1.6, 16, 8, true), holoMat);
    dress.position.y = 1.3;
    holoAvatar.add(dress);

    // 雙手 (右手指揮戰機抬升，左手持戰術面板)
    const armR = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 0.9), glowMat);
    armR.position.set(-0.55, 2.6, 0.2);
    armR.rotation.z = Math.PI / 3;
    armR.rotation.x = -Math.PI / 4;
    holoAvatar.add(armR);

    const armL = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 0.8), glowMat);
    armL.position.set(0.5, 2.3, 0.1);
    armL.rotation.z = -Math.PI / 4;
    holoAvatar.add(armL);

    // 全息戰術懸浮環 (Holographic Tactical HUD Rings)
    const hudRing1 = new THREE.Mesh(new THREE.RingGeometry(0.9, 0.95, 32), glowMat);
    hudRing1.rotation.x = Math.PI / 2;
    hudRing1.position.y = 2.4;
    holoAvatar.add(hudRing1);

    const hudRing2 = new THREE.Mesh(new THREE.RingGeometry(1.2, 1.25, 32), glowMat);
    hudRing2.rotation.x = Math.PI / 2;
    hudRing2.position.y = 1.8;
    holoAvatar.add(hudRing2);

    holoGroup.add(holoAvatar);
    carrier.add(holoGroup);
    scene.add(carrier);

    // 3. 伴飛護航戰機
    function createFighter() {
      const g = new THREE.Group();
      const b = new THREE.Mesh(new THREE.ConeGeometry(0.4, 2.4, 4), darkMetalMat);
      b.rotation.y = Math.PI / 4;
      b.rotation.x = -Math.PI / 2;
      g.add(b);
      const wingGeo = new THREE.BufferGeometry();
      wingGeo.setAttribute('position', new THREE.BufferAttribute(new Float32Array([
        0,0,-0.5, -2,0,1, 0,0,0.7,
        0,0,-0.5, 0,0,0.7, 2,0,1
      ]), 3));
      wingGeo.computeVertexNormals();
      g.add(new THREE.Mesh(wingGeo, armorMat));
      const f = new THREE.Mesh(new THREE.SphereGeometry(0.12, 8, 8), new THREE.MeshBasicMaterial({ color: 0x00E5FF }));
      f.position.set(0, 0, 1.2);
      g.add(f);
      return g;
    }
    const fL = createFighter();
    const fR = createFighter();
    scene.add(fL);
    scene.add(fR);

    // 星塵粒子
    const starGeo = new THREE.BufferGeometry();
    const starPos = new Float32Array(3000 * 3);
    for(let i=0; i<3000*3; i++) starPos[i] = (Math.random() - 0.5) * 150;
    starGeo.setAttribute('position', new THREE.BufferAttribute(starPos, 3));
    scene.add(new THREE.Points(starGeo, new THREE.PointsMaterial({ color: 0x94a3b8, size: 0.16 })));

    // 燈光
    const key = new THREE.DirectionalLight(0xffffff, 3.2);
    key.position.set(15, 20, 15);
    scene.add(key);
    const fill = new THREE.DirectionalLight(0x00E5FF, 2.0);
    fill.position.set(-15, -10, -10);
    scene.add(fill);

    // 動畫時序
    let clock = new THREE.Clock();
    function animate() {
      requestAnimationFrame(animate);
      const t = clock.getElapsedTime();

      // 全息微幅呼吸閃爍與光環旋轉
      holoMat.opacity = 0.65 + Math.sin(t * 12) * 0.15;
      beamMat.opacity = 0.15 + Math.sin(t * 8) * 0.05;
      hudRing1.rotation.z = t * 1.5;
      hudRing2.rotation.z = -t * 1.0;
      holoAvatar.position.y = Math.sin(t * 2.0) * 0.08; // 浮空微幅沉浮
      armR.rotation.x = -Math.PI / 4 + Math.sin(t * 3.0) * 0.15; // 指揮手臂擺動

      // 航母沉浮
      carrier.position.y = Math.sin(t * 0.4) * 0.3;

      // 護航戰機動態
      fL.position.set(-8.0 + Math.sin(t * 0.8) * 0.5, 2.0 + Math.cos(t * 0.9) * 0.6, -3 + Math.sin(t) * 2);
      fL.rotation.z = Math.sin(t * 0.8) * 0.2;
      fR.position.set(8.0 + Math.cos(t * 0.7) * 0.5, 1.8 + Math.sin(t * 0.85) * 0.6, -1 + Math.cos(t) * 2);
      fR.rotation.z = -Math.cos(t * 0.7) * 0.2;

      // 電影特寫運鏡：由低角度正面仰拍「全息小米與航母甲板」，再繞行至戰機側視
      camera.position.x = Math.sin(t * 0.25) * 16;
      camera.position.z = -6 + Math.cos(t * 0.25) * 18;
      camera.position.y = 4.0 + Math.sin(t * 0.2) * 2.5;
      camera.lookAt(0, 2.2, -6); // 永遠對焦全息小米

      renderer.render(scene, camera);
    }
    animate();

    // 瀏覽器 60 FPS 錄製管線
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
        status.innerText = "狀態：正在捕捉全息人物指揮電影影格...";
        setTimeout(() => {
          if (isRecording) {
            mediaRecorder.stop();
            isRecording = false;
            btn.innerText = "⏺️ 一鍵渲染並錄製 10 秒全息大片";
            status.innerText = "狀態：全息大片錄製完成！已自動下載成片！";
          }
        }, 10000);
      }
    }

    function saveVideo() {
      const blob = new Blob(recordedChunks, { type: 'video/webm' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = "PHANToM_Hologram_Xiaomi_Deck_04.webm";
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

HTML_PATH.write_text(HTML_CONTENT, encoding="utf-8")
print(f"[✔] CVN-01 Hologram Deck Director updated: {HTML_PATH}")
print("[🚀] PRODUCTION READY: Launch by double-clicking run_3d_cinema.bat or F5")