# PHANToM Grid :: Zero-Touch 輕量化系統遙測與 50GB VRAM 監控看板規格白皮書
> **模組代號**：`PG-MOD-47-TELEMETRY-DASHBOARD`  
> **標準規範**：`STD-SPEC-TELEMETRY-VRAM-01` | ASIL-D 功能安全 | LAW-ENG-09 沙盒隔離 | 2-Pass ZDR (0.00MB)  
> **核心架構**：Rust 雙軌探針採集 ➔ 記憶體共享環形緩衝區 (Ring Buffer) ➔ 零拷貝 SSE/WebSocket 推流 ➔ 輕量化 WebGL/Canvas 前端看板  
> **極限指標**：監控 CPU/GPU 額外開銷 < 0.5% | 幀大小 ~64 Bytes | 延遲 < 10ms | 60 FPS Canvas 2D / WebGL 渲染

---

## 🎖️ 一、系統遙測架構拓撲（四圖一表核心視圖）

### 1.1 圖一：系統遙測主架構拓撲圖 (System Topology)

```mermaid
flowchart LR
    subgraph Sandbox["鏡像沙盒隔離層 (LAW-ENG-09)"]
        direction TB
        NVML["NVML / ROCm 硬體探針<br/>(10ms 輪詢)"]
        FSM["四階段狀態機鉤子<br/>(Ingress/Staging/Compute/Gov)"]
        OLLAMA["Ollama 推理引擎遙測<br/>(Token/s & KV-Cache)"]
    end

    subgraph Core["Rust 遙測中樞 (Zero-Allocation)"]
        direction TB
        RING["無鎖環形緩衝區<br/>(Lock-Free Ring Buffer)"]
        BREAKER["50GB VRAM 熔斷器<br/>(硬體級緊急中斷)"]
        ZDR["ZDR 銷毀與 SHA-256 簽章<br/>(Governance 階段觸發)"]
    end

    subgraph Transport["輕量傳輸層"]
        SSE["Axum SSE / WebSocket<br/>(Binary MessagePack / JSON 推流)"]
    end

    subgraph Frontend["視覺化前端看板 (WebGPU / Canvas)"]
        UI1["VRAM 水位與熔斷警戒線"]
        UI2["四階段生命週期甘特圖"]
        UI3["多腦算力負載熱力圖"]
    end

    NVML --> RING
    FSM --> RING
    OLLAMA --> RING
    RING --> BREAKER
    RING --> SSE
    SSE --> UI1
    SSE --> UI2
    SSE --> UI3
    BREAKER -.->|觸發熔斷| ZDR
```

---

### 1.2 圖二：四階段執行生命週期時序圖 (Lifecycle Sequence)

```mermaid
sequenceDiagram
    autonumber
    participant App as Level 2 運算模組
    participant FSM as 四階段狀態機
    participant Probe as NVML / Rust 探針
    participant Ring as Bounded Ring Buffer
    participant Breaker as 50GB 熔斷器
    participant SSE as Axum SSE 伺服器
    participant UI as Canvas 60FPS 前端

    Note over App,UI: 階段 1: Ingress (模組初始化與資源預配)
    App->>FSM: enter_phase(1, "Ingress")
    Probe->>Ring: push(timestamp, phase=1, vram=1.2GB, brain=Idle)
    Ring->>SSE: broadcast_frame(~64 bytes)
    SSE->>UI: stream frame ➔ 點亮 Ingress 綠燈

    Note over App,UI: 階段 2: Staging (張量/Prompt 載入與記憶體映射)
    App->>FSM: enter_phase(2, "Staging")
    Probe->>Ring: push(timestamp, phase=2, vram=12.4GB, brain=Rust)
    Ring->>SSE: broadcast_frame
    SSE->>UI: 繪製甘特圖與 VRAM 爬升曲線

    Note over App,UI: 階段 3: Compute (多腦高頻推論 / 壓測執行)
    App->>FSM: enter_phase(3, "Compute")
    loop 每 10ms ~ 50ms 探針輪詢
        Probe->>Ring: push(timestamp, phase=3, vram=38.6GB, brain=Dual-Brain)
        Ring->>Breaker: check_vram_safety(38.6GB < 50GB)
        Ring->>SSE: stream 60FPS
        SSE->>UI: 即時波形更新 (uPlot/Canvas)
    end

    alt VRAM 突破 50GB 熔斷水位 (E-STOP)
        Breaker->>App: SIGKILL / Hard Interrupt
        Breaker->>FSM: force_emergency_governance()
        Breaker->>UI: 觸發紅色警報彈窗與鎖定
    end

    Note over App,UI: 階段 4: Governance (物理清零與存證)
    App->>FSM: enter_phase(4, "Governance")
    App->>App: 2-Pass ZDR (0xAA -> 0x00) 記憶體覆寫銷毀
    App->>Ring: push(timestamp, phase=4, vram=0.00MB, zdr_hash="SHA256:7f3a...")
    Ring->>SSE: broadcast final frame
    SSE->>UI: 鎖定 ZDR 綠色盾牌徽章與 SHA-256 憑證
```

---

### 1.3 圖三：ASIL-D 狀態機轉移圖 (State Machine)

```mermaid
stateDiagram-v2
    [*] --> Idle: 系統拉起 (Zero-Touch Boot)
    Idle --> Ingress: 模組註冊與探針就緒 (Phase 1)
    Ingress --> Staging: 記憶體映射與環形緩衝啟動 (Phase 2)
    Staging --> Compute_Normal: 算力推論 VRAM < 48GB (Phase 3)
    
    state Compute_Normal {
        [*] --> Polling_10ms
        Polling_10ms --> Buffer_Rolling: 無鎖寫入 Ring Buffer
        Buffer_Rolling --> Polling_10ms
    }

    Compute_Normal --> Warning_48GB: VRAM >= 48GB (預警區)
    Warning_48GB --> Compute_Normal: 負載下降 < 48GB
    Warning_48GB --> Breaker_Meltdown: VRAM >= 51200MB (50GB 硬熔斷)

    state Breaker_Meltdown {
        [*] --> SIGKILL_Process: 旁路直發中斷訊號
        SIGKILL_Process --> Force_ZDR: 強制釋放與物理置零
    }

    Compute_Normal --> Governance: 運算正常收官 (Phase 4)
    Breaker_Meltdown --> Governance: 熔斷緊急降級
    
    state Governance {
        [*] --> ZDR_2Pass_Wipe: 0xAA -> 0x00 物理覆寫
        ZDR_2Pass_Wipe --> Generate_SHA256: 產出審計憑證
        Generate_SHA256 --> Lock_UI_State: 前端鎖定歸零看板
    }

    Governance --> Idle: 任務重置 / 下一輪工單
```

---

### 1.4 圖四：50GB VRAM 熔斷與 ZDR 安全防禦拓撲 (Defense Matrix Topology)

```mermaid
flowchart TD
    subgraph HW["硬體與驅動層"]
        GPU["NVIDIA GPU / ROCm"]
        NVML_LIB["libnvidia-ml.so / nvml.dll"]
    end

    subgraph Kernel["PG-MOD-47 Rust 遙測微內核 (Zero-Allocation)"]
        PROBE["NVML C ABI 探針<br/>10ms 輪詢 (主記憶體執行)"]
        RING_BUF["固定大小環形緩衝區<br/>1,200 幀 / 256KB 上限"]
        SAFE_LOGIC{"顯存水位判斷"}
        NORMAL["正常狀態<br/>VRAM < 48GB"]
        WARN["預警狀態<br/>48GB <= VRAM < 50GB"]
        ESTOP["ASIL-D 硬熔斷<br/>VRAM >= 51200MB"]
        ZDR_OP["2-Pass ZDR 清零算子<br/>0xAA ➔ 0x00 覆寫"]
        SHA_GEN["SHA-256 審計憑證生成"]
    end

    subgraph Service["Axum 傳輸服務"]
        ENDPOINT["GET /telemetry/stream<br/>SSE Server-Sent Events"]
        STATIC_WEB["GET /dashboard<br/>內嵌純靜態單頁 Canvas"]
    end

    GPU --> NVML_LIB --> PROBE
    PROBE --> RING_BUF
    RING_BUF --> SAFE_LOGIC
    SAFE_LOGIC -->|< 48GB| NORMAL
    SAFE_LOGIC -->|>= 48GB| WARN
    SAFE_LOGIC -->|>= 50GB| ESTOP
    ESTOP -->|SIGKILL 運算子進程| ZDR_OP
    NORMAL --> ENDPOINT
    WARN --> ENDPOINT
    ESTOP --> ENDPOINT
    ZDR_OP --> SHA_GEN --> ENDPOINT
    ENDPOINT --> STATIC_WEB
```

---

### 1.5 表一：遙測數據結構定義與資源調配矩陣 (Telemetry Frame Schema & Resource Matrix)

| 欄位名稱 (Field) | 資料型別 (Type) | 位元組 (Bytes) | 說明 (Description) | 視覺化對應元件 (UI Mapping) |
| :--- | :---: | :---: | :--- | :--- |
| `timestamp_ms` | `u64` | 8 | Unix 毫秒級時間戳記 | 時間軸 X 軸即時座標標籤 |
| `module_id` | `String` (24B) | $\le 24$ | 當前執行之 Level 2 模組名稱 | 看板頂部主標題與任務徽章 |
| `lifecycle_phase` | `u8` | 1 | 1: Ingress, 2: Staging, 3: Compute, 4: Governance | 四階段指示燈與生命週期甘特圖 |
| `vram_used_mb` | `u32` | 4 | 當前 GPU 已用顯存 (MB) | VRAM 即時折線圖主曲線 (青藍) |
| `vram_limit_mb` | `u32` | 4 | 熔斷警戒水位 (預設 51200 MB / 50GB) | 紅色水平熔斷警戒虛線 |
| `compute_brain` | `u8` | 1 | 0: Idle, 1: Rust Core, 2: Ollama, 3: Dual-Brain | 多腦算力調度狀態方塊與熱力條 |
| `zdr_audit_hash` | `Option<String>` | 16~64 | 任務結束後完成 2-Pass 之 SHA-256 前綴憑證 | Governance 閉環狀態盾牌徽章 |
| **總幀負載 (Frame)** | **Struct** | **~64 Bytes** | **二進制/輕量 JSON 串流，極致零拷貝** | **頻寬消耗可忽略 (<0.01%)** |

---

## 🏛️ 二、核心架構分層實作規範

### 2.1 第一層：Rust 核心採集與熔斷引擎（零額外顯存佔用）
1. **硬體級探針 (`nvml-wrapper` / C ABI)**：
   - 透過 C ABI 直連 NVML，以 10ms~50ms 頻率讀取顯存（Used VRAM）、頻寬利用率、GPU 溫度與功耗。
   - 全程在系統主記憶體（RAM）執行，**GPU VRAM 額外佔用嚴格為 0.00 MB**。
2. **四階段狀態機遙測鉤子**：
   - 於 Level 2 模組之 Ingress、Staging、Compute、Governance 埋設輕量 tracing 事件，記錄各階段耗時與峰值。
3. **50GB VRAM 熔斷保護閉環**：
   - 內建安全門禁：48GB 預警（黃橘高亮）、50GB（51200MB）硬熔斷。
   - 超標時繞過前端直發中斷訊號，並自動切入 Governance 觸發 2-Pass ZDR 清零與 SHA-256 存證。

### 2.2 第二層：無鎖環形緩衝區與串流傳輸（tokio + axum）
1. **固定記憶體佔用（Bounded Ring Buffer）**：
   - 固定保留最近 60 秒（1,200 筆遙測幀），總 RAM 佔用鎖定 $< 256\text{ KB}$。舊數據自動覆寫，無 OOM 洩漏風險，天然符合 ZDR 不落地。
2. **高效能推流協定（SSE / WebSocket）**：
   - 本地端點：`http://127.0.0.1:9090/telemetry/stream`。
   - 幀大小 $\approx 64\text{ Bytes}$，網路開銷趨近於零。

### 2.3 第三層：無頭自動化與輕量化視覺前端（Single-File Canvas）
1. **純靜態單頁應用 (Single-File HTML/Canvas)**：
   - 零依賴，不依賴 Node.js 或肥大圖表庫。純原生 HTML5 Canvas 2D，60 FPS 流暢更新。
2. **視覺組件矩陣**：
   - **組件 1：VRAM 即時水位曲線**：50GB 紅色熔斷虛線、48GB 橘色預警線、當前顯存即時跳動數值與峰值。
   - **組件 2：四階段生命週期狀態**：Ingress / Staging / Compute / Governance 步進指示燈與耗時甘特圖。
   - **組件 3：多腦算力負載熱力圖**：Idle / Rust Core / Ollama / Dual-Brain 即時調度狀態指示。
   - **組件 4：Governance 閉環徽章**：2-Pass ZDR (0.00MB) 狀態標籤與 SHA-256 審計雜湊展示。

---

## ⚡ 三、黃金不變量與驗收門禁 (Invariants)
1. **CPU/GPU 額外開銷天條**：遙測核心 CPU 佔用 $\le 0.5\%$，GPU VRAM 佔用嚴格為 $0.00\text{ MB}$。
2. **50GB 硬熔斷天條**：一旦 VRAM $\ge 51200\text{ MB}$，$\le 10\text{ms}$ 內觸發 E-STOP 熔斷並清空。
3. **ZDR 物理置零天條**：任務收官後執行 2-Pass（`0xAA -> 0x00`）覆寫，殘留 VRAM 斷言精確為 $0.00\text{ MB}$。
4. **無頭自動拉起天條**：支援 `--zero-touch` 靜默守護模式與獨立 `.bat` 一鍵拉起瀏覽器看板。
