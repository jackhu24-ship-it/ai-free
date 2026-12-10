# PHANToM Grid :: `PG-MOD-89-EDGE-NCNN-VISION` (`mod_edge_ncnn_vision_stream v1.0-SS`) 架構白皮書

> **模組番號**：`PG-MOD-89-EDGE-NCNN-VISION`  
> **標準代號**：`mod_edge_ncnn_vision_stream`  
> **定位**：ARM / Raspberry Pi 5 邊緣端 NCNN 半精度低延遲視覺推論、信心度遲滯防抖、雙流無鎖環形緩衝區與 Arduino 雙軸雲台控制管線  
> **安全不變量**：VRAM 硬熔斷 `< 50.0 GB` ｜ SoC 溫控 `75°C` 預警 / `82°C` 熔斷 ｜ `1.35x` 剛性阻尼 ｜ Pre-ZDR Zero-PII 蒸餾 ｜ 3-Pass DoD ZDR (`0xAA -> 0x55 -> 0x00`, `0.00 MB`) ｜ 8% 統帥 HITL 門禁

---

## 一、去蕪存菁審計紀錄（相較外部草稿之 7 項核心強化）
1. **目錄對齊（Rule 272）**：草稿指定放於未共接根目錄 → 修正入庫至 `04_功能模組庫_Level2_Modules/完成共接/mod_edge_ncnn_vision_stream/`，杜絕未共接孤兒模組與雙胞胎（PITFALL-117）。
2. **補齊憲法級 50.0 GB VRAM 熔斷與 3-Pass DoD ZDR**：草稿僅含 SoC 溫控與 `0xFF -> 0x00` 兩輪清零 → 升級為 `vram_used_gb >= 50.0` 硬熔斷 ＋ 真實 3-Pass DoD (`0xAA -> 0x55 -> 0x00`) 覆寫歸零（`0.00 MB` 殘留）。
3. **實裝信心度雙門檻遲滯（Hysteresis）與類別跳變防抖**：草稿分析指出 320px 小目標易發生「滑鼠瞬間誤判成湯匙」卻未寫入程式 → 實裝 `conf_acquire = 0.55` / `conf_hold = 0.35` 雙門檻與 `class_switch_confirm_frames >= 2` 類別鎖定防抖。
4. **實裝真正五態動態阻尼狀態機**：`IDLE_INIT` / `HIGH_SPEED_TRACKING` / `DAMPED_COASTING` / `TARGET_LOST_HOLD` / `DEGRADED_SAFE_MODE` / `ZDR_TEARDOWN` 與圖三完全 1:1 對齊。
5. **實裝固定容量雙流環形緩衝區（`DualStreamRingBuffer`）**：Stream A（視覺推論）與 Stream B（雲台串口指令）真正透過固定槽位環形緩衝區非同步解耦，滿載採 overwrite-oldest 零動態擴容。
6. **補齊 Pre-ZDR Zero-PII 經驗蒸餾與 8% 統帥 HITL 橋接**：每次熔斷或清零前剝離影像像素與裝置路徑，僅將抽象調優規律寫入 `assets/audit_receipts/distilled_skills_ss.jsonl`；實戰熔斷透過 `src/hitl_gate_bridge.py` 推上 `:9091` 戰情台（測試模式 `push_to_hud=False` 防洗版）。
7. **FPS 計算可注入 `dt_ms` 與連續低幀率門檻**：修正高速單元測試時間差失真問題，同時支援真實連續低 FPS 降級（`160x160`）與極端卡死熔斷。

---

## 二、四圖一表架構藍圖

### 圖一：系統總體拓撲圖 (`diagrams/01_topology.mmd`)
```mermaid
graph TD
    subgraph Edge_Vision["Edge Vision Ingress and NCNN Inference (Pi 5 / ARM)"]
        CAM["Camera Ingress (0/1, Flip, uint8)"] --> PRE["Preprocess and Dynamic ROI (320x320 / FP16)"]
        PRE --> NCNN["NCNN Inference Kernel (YOLOv8n / 11n / 26n)"]
        NCNN --> HYST["Confidence Hysteresis and Class Lock Filter"]
    end

    subgraph Grid_Core["PHANToM Grid Dual-Stream Core (Lock-Free Ring Buffer)"]
        HYST --> RB["Fixed-Capacity Dual-Stream Ring Buffer"]
        RB --> DAMPER["5-State Damped Centroid Filter (1.35x Damping)"]
        DAMPER --> PID["Pan-Tilt Kinematic Solver (UART Packet)"]
        GOV["Thermal / FPS / 50GB VRAM Fuse Guard"] -.->|Degrade / E-STOP| PRE
        GOV -.->|8pct HITL Gate| HUD["7-Inch HUD :9091"]
        GOV -.->|Pre-ZDR Distill + 3-Pass DoD| ZDR["ZDR Zeroizer (0xAA->0x55->0x00)"]
    end

    subgraph Actuator_HW["External Actuator Hardware"]
        PID -->|UART 115200bps| ARD["Arduino Controller"]
        ARD -->|PWM| SERVO["2-Axis Pan-Tilt Gimbal"]
    end
```

### 圖二：全生命週期時序圖 (`diagrams/02_sequence.mmd`)
```mermaid
sequenceDiagram
    autonumber
    participant Runner as EdgeNcnnVisionRunner
    participant Kernel as NcnnEdgeVisionKernel
    participant RingBuf as DualStreamRingBuffer
    participant Guard as ThermalFpsVramGuard
    participant Serial as ArduinoSerialBridge
    participant ZDR as PreZdrAndDoDZdr

    Runner->>Kernel: _phase1_ingress(): validate frame, temp_c, vram_gb
    Runner->>Kernel: _phase2_staging(): zero-reuse 320x320 FP16 tensor
    loop Dual-Stream Tracking Loop (Target 22-25 FPS)
        Runner->>Kernel: _phase3_compute(): Stream A NCNN infer + hysteresis
        Kernel-->>RingBuf: push(FrameTrackPacket) [overwrite-oldest, zero-alloc]
        RingBuf->>Serial: Stream B pop() -> damped Pan/Tilt UART packet
        Serial-->>Runner: ACK / command telemetry
    end
    Runner->>Guard: _phase4_governance(): check VRAM < 50GB, temp < 82C, FPS >= 15
    alt Circuit Tripped or Shutdown
        Guard->>Serial: emergency STOP (PAN:0.00,TILT:0.00,STOP)
        Guard->>ZDR: Pre-ZDR Zero-PII distill + 3-Pass DoD overwrite (0.00MB)
        ZDR-->>Runner: WORM SHA-256 audit receipt
    end
```

### 圖三：動態數值與阻尼狀態圖 (`diagrams/03_state_damping.mmd`)
```mermaid
stateDiagram-v2
    [*] --> IDLE_INIT : Module armed and model ready
    IDLE_INIT --> HIGH_SPEED_TRACKING : Valid target acquired (conf >= 0.55)
    HIGH_SPEED_TRACKING --> DAMPED_COASTING : Occlusion or jump > 0.25 (1.35x damping)
    DAMPED_COASTING --> HIGH_SPEED_TRACKING : Target re-locked and stabilized
    DAMPED_COASTING --> TARGET_LOST_HOLD : Coasting frames exceeded hold window
    TARGET_LOST_HOLD --> HIGH_SPEED_TRACKING : Target re-acquired
    TARGET_LOST_HOLD --> DEGRADED_SAFE_MODE : Temp >= 75C or FPS < 15.0
    HIGH_SPEED_TRACKING --> DEGRADED_SAFE_MODE : Temp >= 75C or FPS < 15.0
    DEGRADED_SAFE_MODE --> HIGH_SPEED_TRACKING : Thermal and FPS recovered
    DEGRADED_SAFE_MODE --> ZDR_TEARDOWN : Temp >= 82C or VRAM >= 50GB
    HIGH_SPEED_TRACKING --> ZDR_TEARDOWN : Temp >= 82C or VRAM >= 50GB
    ZDR_TEARDOWN --> [*] : 3-Pass DoD ZDR (0.00MB) complete
```

### 圖四：安全邊界與顯存熔斷圖 (`diagrams/04_safety_boundaries.mmd`)
```mermaid
graph LR
    subgraph Input_Boundary["Input and Model Boundary"]
        A1["Shape [H,W,3] Finite Check"] --> A2["320x320 FP16 (160x160 Degraded)"]
        A2 --> A3["Hysteresis Acquire/Hold + Class Lock"]
    end

    subgraph Runtime_Fuse["Runtime Fuse and Hardware Boundary"]
        B1["VRAM Hard Fuse (< 50.0 GB)"] --> B4{"Any Trip?"}
        B2["SoC Thermal Guard (75C Warn / 82C Trip)"] --> B4
        B3["FPS Floor Guard (< 15.0 FPS Streak)"] --> B4
        B4 -->|No| B5["Nominal Dual-Stream Pan-Tilt Output"]
        B4 -->|Yes| B6["Motor E-STOP + 8pct HITL Ticket"]
    end

    subgraph ZDR_Boundary["Pre-ZDR and 3-Pass DoD ZDR"]
        C1["Pre-ZDR Zero-PII Rule Distill"] --> C2["3-Pass Overwrite (0xAA -> 0x55 -> 0x00)"]
        C2 --> C3["0.00 MB Residue + WORM SHA-256"]
    end

    A3 --> B1
    A3 --> B2
    A3 --> B3
    B6 --> C1
```

### 表一：全階段資源調配與防禦矩陣
詳見純 ASCII 基準表 [`docs/TABLE_01_DEFENSE_MATRIX.md`](./TABLE_01_DEFENSE_MATRIX.md) 與英文規格書 [`docs/SPEC_EN_PURE_ASCII.md`](./SPEC_EN_PURE_ASCII.md)。
