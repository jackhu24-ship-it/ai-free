# TASK-008: PHANTOM GRID :: BLACK-BOX EVENT RECORDER (UN R160 車載黑盒子 EDR 環形緩衝區與法院級碰撞波形重構儀)

**任務編號**：`TASK-PG-2026-008`（第四把神級兵器）  
**分派對象**：特戰工兵 Bob (C:\ibm-bob\01_WORKSPACE)  
**最高指揮官指導**：「打造出來多是 PHANTOM GRID」與「第四把：UN R160 車載黑盒子 EDR 環形緩衝區」——符合聯合國 UN R160、NHTSA 49 CFR Part 563 與 ISO 26262 國際標準，以 100Hz 高頻採樣事故前 5.0 秒至事故後 5.0 秒物理遙測數據鏈式保存，直出法院級採信的純向量碰撞波形圖（`edr_crash_waveform.svg`）！

---

## 1. 任務背景與目標
車載事件數據記錄儀（Event Data Recorder, EDR）是智能車聯網與自駕安全事故責任裁決的核心黑盒子。
工兵 Bob 必須利用 50 Bobcoins 雲端 GPU 算力，打造一套完全零外部依賴、純本地運行的單一獨立 Python CLI 工具：
**`phantom_grid_edr.py`**（支援別名 `pg-edr`）及配套單元測試 `test_phantom_grid_edr.py`。

---

## 2. 核心架構與功能規格

### 2.1 終端 ASCII 戰袍與品牌烙印 (Visual Branding)
執行時輸出標準大型 PHANTOM GRID 戰袍：
```text
================================================================================
██████╗ ██╗  ██╗ █████╗ ███╗   ██╗████████╗ ██████╗ ███╗   ███╗     ██████╗ ██████╗ ██╗██████╗ 
██╔══██╗██║  ██║██╔══██╗████╗  ██║╚══██╔══╝██╔═══██╗████╗ ████║    ██╔════╝ ██╔══██╗██║██╔══██╗
██████╔╝███████║███████║██╔██╗ ██║   ██║   ██║   ██║██╔████╔██║    ██║  ███╗██████╔╝██║██║  ██║
██╔═══╝ ██╔══██║██╔══██║██║╚██╗██║   ██║   ██║   ██║██║╚██╔╝██║    ██║   ██║██╔══██╗██║██║  ██║
██║     ██║  ██║██║  ██║██║ ╚████║   ██║   ╚██████╔╝██║ ╚═╝ ██║    ╚██████╔╝██║  ██║██║██████╔╝
╚═╝     ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═══╝   ╚═╝    ╚═════╝ ╚═╝     ╚═╝     ╚═════╝ ╚═╝  ╚═╝╚═╝╚═════╝ 
================================================================================
              PHANTOM GRID™ :: BLACK-BOX EVENT RECORDER v1.0.0
         UN R160 Compliant ✕ 100Hz Ring Buffer ✕ Court-Admissible Vector Waveform
           Commanded by Jack Hu ✕ Offline Zero-Dependency Architecture
================================================================================
```

### 2.2 三大車規級黑盒子核心模組 (Core Engines)

1. **100Hz 高頻環形緩衝區 (100Hz Circular Ring Buffer)**：
   - 事故觸發前 5.0 秒（Pre-Crash, 500 個取樣點）至事故後 5.0 秒（Post-Crash, 500 個取樣點），總計 1,000 個高頻確定性取樣點。
   - 採樣信號欄位包含：
     * `timestamp_ms`：微秒級硬體時間戳
     * `vehicle_speed_kmh`：車速 (km/h)
     * `engine_throttle_pct`：油門踏板開度 (%)
     * `brake_switch`：煞車踏板觸發狀態 (0: 未踩, 1: 踩下)
     * `longitudinal_accel_g`：縱向加速度 G 值 (-5.0G ~ +5.0G)
     * `lateral_accel_g`：橫向加速度 G 值 (-3.0G ~ +3.0G)
     * `steering_wheel_angle_deg`：方向盤轉角 (-720° ~ +720°)
     * `seatbelt_status`：安全帶扣緊狀態 (Buckled / Unbuckled)
     * `airbag_deployed`：安全氣囊爆開觸發旗標 (True/False)

2. **法院級不可篡改 Merkle-Tree 鏈式防偽簽核器 (Court-Admissible Evidence Chain)**：
   - 每個 10ms 採樣點計算局部 SHA-256 哈希，並與前一節點哈希進行鏈式遞迴關聯（Blockchain-like Hash Chain）。
   - 事故觸發瞬間自動封裝 Merkle Root 根哈希，注入統帥授權簽章與 UTC ISO 時間戳，確保障庭鑑定 100% 不可事後逆向偽造或竄改。

3. **純向量事故多軌衝擊波形重構圖直出 (Direct SVG Waveform Renderer)**：
   - 無需第三方 matplotlib 或 numpy，純代碼輸出 1200x700 工業法院級純向量 SVG（`edr_crash_waveform.svg`）。
   - 多軌同步呈現：車速曲線、縱向 G 值驟降峰值（Impact Peak）、煞車與氣囊觸發標記（Airbag Deployment Trigger Mark）、方向盤動態軌跡。
   - 具備法規網格刻度、時間軸零點（t = 0.0s 碰撞點）霓虹高亮標示線與防偽 SHA-256 浮水印。

### 2.3 CLI 子指令規範 (Command Suite)
- **`record [--duration 10] [--rate 100]`**：啟動 100Hz 採樣模擬與環形緩衝區錄製。
- **`trigger [--event crash] [--speed 105.0] [--g -4.2]`**：注入碰撞觸發事件，鎖定前後 5 秒共 1,000 點數據鏈。
- **`plot [--data crash_event.json] [--out edr_crash_waveform.svg]`**：渲染法院級純向量碰撞波形重構圖。
- **`verify [--file crash_event.json]`**：逐節點驗算 SHA-256 鏈式指紋，確認司法證據鏈無篡改。
- **`info`**：輸出 UN R160 法規規格、授權指針與統帥徽記。

---

## 3. 代碼與安全規範
- 零外部依賴，純標準庫（sys, os, time, json, hashlib, math, struct 等）。
- 完整類型提示 (Type Hints) 與清晰 docstrings。
- 單元測試 `test_phantom_grid_edr.py` 覆蓋 1,000 點環形緩衝區滾動、Merkle 防偽校驗、SVG 渲染與 CLI 調用，確保 `pytest` 100% 全綠 PASS！

---
**發布節點**：PHANTOM GRID Command HQ ✕ 小米海關  
