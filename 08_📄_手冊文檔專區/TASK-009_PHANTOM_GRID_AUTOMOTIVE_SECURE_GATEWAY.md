# TASK-009: PHANTOM GRID :: TITANIUM AUTOMOTIVE SECURE GATEWAY & FUZZER (車載神經網關與模糊測試神盾)

**任務編號**：`TASK-PG-2026-009`  
**分派對象**：特戰工兵 Bob (C:\ibm-bob\01_WORKSPACE)  
**最高指揮官指導**：「第5把做個跟車載系統有關係神級般工具」——全世界第一套專屬車載 CAN-FD / AUTOSAR E2E 安全網關、高並發 DBC 編解碼與軍事級模糊測試儀！

---

## 1. 任務背景與目標
當代車載系統（Vector CANoe 等）授權費高昂、封閉且笨重，缺乏現代 AI 級模糊測試（Fuzzing）與開箱即用的安全防護。
工兵 Bob 必須利用 50 Bobcoins 雲端 GPU 算力，鍛造出第五把神級軍火：
**`phantom_grid_auto.py`**（支援別名 `pg-auto`）及配套單元測試 `test_phantom_grid_auto.py`。

---

## 2. 核心架構與五大神級模組 (The 5 Divine Modules)

### 2.1 終端 ASCII 戰袍與品牌烙印 (Visual Branding)
執行時輸出標準 PHANTOM GRID 戰袍：
```text
================================================================================
██████╗ ██╗  ██╗ █████╗ ███╗   ██╗████████╗ ██████╗ ███╗   ███╗     ██████╗ ██████╗ ██╗██████╗ 
██╔══██╗██║  ██║██╔══██╗████╗  ██║╚══██╔══╝██╔═══██╗████╗ ████║    ██╔════╝ ██╔══██╗██║██╔══██╗
██████╔╝███████║███████║██╔██╗ ██║   ██║   ██║   ██║██╔████╔██║    ██║  ███╗██████╔╝██║██║  ██║
██╔═══╝ ██╔══██║██╔══██║██║╚██╗██║   ██║   ██║   ██║██║╚██╔╝██║    ██║   ██║██╔══██╗██║██║  ██║
██║     ██║  ██║██║  ██║██║ ╚████║   ██║   ╚██████╔╝██║ ╚═╝ ██║    ╚██████╔╝██║  ██║██║██████╔╝
╚═╝     ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═══╝   ╚═╝    ╚═════╝ ╚═╝     ╚═╝     ╚═════╝ ╚═╝  ╚═╝╚═╝╚═════╝ 
================================================================================
    PHANTOM GRID™ :: TITANIUM AUTOMOTIVE SECURE GATEWAY & PROTOCOL FUZZER v1.0.0
          Commanded by Jack Hu ✕ Offline Zero-Dependency Architecture
================================================================================
```

### 2.2 五大神級技術規格：
1. **DBC 微秒級二進位解碼與封包引擎 (DBC Codec Engine)**：
   - 支援 Vector 標準 DBC 格式（BO_ 訊息與 SG_ 訊號）。
   - 純本地代碼處理 Little-Endian (Intel) 與 Big-Endian (Motorola) 位元排布、符號位補碼擴展、Scale/Offset 浮點縮放。
   - 1 秒內可完成 100,000 幀訊號的精確無損編解碼。

2. **AUTOSAR E2E Profile 4 安全防護協議 (CRC32 + Alive Counter)**：
   - 實裝標準 AUTOSAR E2E Profile 4 規範：
     - Data ID（16-bit 唯一校驗識別碼）
     - 4-bit / 8-bit 動態滾動計數器（Alive Counter，偵測丟包與凍結）
     - 32-bit CRC（多項式 `0xF4ACFB13`）
   - 具備防重放攻擊（Anti-Replay Window）與數據篡改瞬間阻斷機制。

3. **軍事級車載模糊測試儀 (Automotive Protocol Fuzzer)**：
   - 內建 4 種破壞性測試模式：
     - `MUTATION`：訊號邊界值溢出與隨機突變（Out-of-Bound Injection）
     - `BIT_FLIP`：隨機翻轉差分位元，檢驗 ECU 容錯
     - `BUS_FLOODING`：100% 匯流排負載泛洪衝擊，測試 Arbitration 仲裁優先級
     - `MALFORMED_DLC`：畸形長度幀（DLC Mismatch）攻擊
   - 自動統計 ECU 存活率、崩潰率與恢復時間（Recovery Time 必須 < 2.0ms）。

4. **UN R160 車載黑盒子 EDR (Event Data Recorder) 環形緩衝區**：
   - 高頻 100Hz 物理遙測數據環形緩衝區（記錄事故前 5 秒與事故後 5 秒）。
   - 採用不可篡改之 Merkle-Tree 鏈式校驗哈希（法院級採信標準）。
   - 自動生成純向量 SVG 碰撞加速度與轉角突波波形圖（`edr_crash_waveform.svg`）。

5. **ISO 14229 UDS 核心診斷模擬神盾 (Diagnostic Shield)**：
   - 支援 0x10 (會話控制)、0x22 (讀取數據識別碼 DID)、0x27 (安全訪問 Seed&Key 挑戰握手)、0x2E (寫入數據)。
   - 內建動態 Seed&Key 加密算法，阻斷非法診斷探測。

### 2.3 CLI 子指令規範 (Command Suite)
- **`pg-auto decode`**：解析 CAN-FD 二進位封包與訊號還原。
- **`pg-auto encode`**：將物理數值打包為符合 AUTOSAR E2E Profile 4 的 64 位元二進位幀。
- **`pg-auto fuzz [--frames 5000] [--mode mutation]`**：執行軍事級模糊測試並輸出 ECU 韌性報告。
- **`pg-auto edr [--trigger crash]`**：提取黑盒子 EDR 數據並直出純向量碰撞波形圖。
- **`pg-auto uds [--service 0x27]`**：模擬 UDS 安全會話與 Seed&Key 握手。
- **`pg-auto info`**：輸出車載神盾規格與統帥大印指紋。

---

## 3. 安全與代碼規範
- 零外部依賴，純 Python 標準庫實現，支援 Windows UTF-8。
- 配套單元測試 `test_phantom_grid_auto.py`，斷言覆蓋率 100%。

---
**發布節點**：PHANTOM GRID Command HQ ✕ 小米海關  
