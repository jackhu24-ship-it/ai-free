# 🦾🏛️ PHANTOM GRID :: SPEC_OMNI_HAND_MASTER (PG-MOD-OMNI-HAND)
## 萬能操控之手四圖一表全域架構技術白皮書

- **模組代號**：`PG-MOD-OMNI-HAND`
- **內部標記**：`SPEC_OMNI_HAND_MASTER`
- **基準路徑**：`03_研發專區/PHANTOM_GRID_Omni_Hand/`
- **安全等級**：ISO 26262 ASIL-D / 零安全漏洞
- **物理銷毀**：0.00 MB ZDR 雙程位元置零 (0xAA -> 0x00)
- **法定落款**：[ 🎖️ COMMANDER JACK HU ✕ 👩‍💼 EXECUTIVE SECRETARY XIAOMI ]

---

## 🏛️ 圖一：四階萬能軟體驅動全域架構圖 (Architecture Diagram)

```mermaid
flowchart TD
    subgraph CommanderZone["👑 最高統帥部與任務輸入層"]
        Jack["🎖️ 最高統帥 Jack Hu / 任務意圖<br>(如: 自動操作 Maya 布光並輸出 4K 影片)"]
    end

    subgraph OrchestratorZone["🧠 超級手仲裁與調度中樞 (07_Arbitration)"]
        Router["⚡ OmniHandRouter (動態路由探測器)"]
        SessionMgr["🔄 SessionKeepAliveManager (會話保活)"]
        Failover["🛡️ AutoFailoverHandler (自動降級與自癒)"]
    end

    subgraph ChannelL1["⚡ L1 原生協議級 (03_Drivers_L1_Native)"]
        MayaSocket["Maya commandPort (Socket 延遲 < 1ms)"]
        BlenderBpy["Blender bpy (內核 Python 直接注入)"]
        AutoCADCom["AutoCAD COM/.NET (向量直接控制)"]
        DockerSock["Docker Engine (Unix/Named Pipe Socket)"]
    end

    subgraph ChannelL2["🌐 L2 MCP 協議網關 (04_Gateway_L2_MCP)"]
        FastMCP["FastMCP Master Server (標準 Tool Schema)"]
        FileMCP["FileSystem MCP / DB MCP / Git MCP"]
    end

    subgraph ChannelL3["⚡ L3 無頭命令列 (05_Headless_L3_CLI)"]
        FFmpegCLI["FFmpeg Headless (60FPS/1440P 批次流)"]
        BlenderBg["Blender -b (無頭算圖農場)"]
        MayapyBg["mayapy (獨立背景批次執行)"]
    end

    subgraph ChannelL4["👁️ L4 視覺與座標托底 (06_Fallback_L4_VisionGUI)"]
        VLM["Screen VLM Locator (螢幕特徵多模態識別)"]
        PrecisionInput["Precision Input Controller (像素級防抖鍵鼠)"]
        LegacyApp["30 年老舊無介面工業軟體擬態"]
    end

    subgraph SafetyGate["🛡️ 海關安全審計門禁 (08_Audit_and_Safety)"]
        Breaker["50GB 顯存/記憶體硬熔斷 (Circuit Breaker)"]
        ZDR["ZDR 行程殘留物理置零 (0.00 MB)"]
        WORM["WORM 一次寫入多次讀取物理審計鋼印"]
    end

    Jack --> Router
    Router --> SessionMgr
    Router --> Failover

    Router -->|優先級 1: 具備 Native API| ChannelL1
    Router -->|優先級 2: 具備 MCP 網關| ChannelL2
    Router -->|優先級 3: 具備 CLI Headless| ChannelL3
    Router -->|優先級 4: 封閉 GUI 兜底| ChannelL4

    ChannelL1 --> SafetyGate
    ChannelL2 --> SafetyGate
    ChannelL3 --> SafetyGate
    ChannelL4 --> SafetyGate
```

---

## ⏱️ 圖二：任務解析、探測與分發時序圖 (Sequence Diagram)

```mermaid
sequenceDiagram
    autonumber
    actor Commander as 🎖️ 最高統帥 Jack Hu
    participant Router as 🧠 超級手路由中樞 (OmniHandRouter)
    participant L1 as ⚡ L1 原生驅動 (Maya/Blender)
    participant L3 as ⚡ L3 無頭管線 (FFmpeg/mayapy)
    participant L4 as 👁️ L4 視覺托底 (VLM)
    participant Target as 🖥️ 目標外部軟體
    participant Safety as 🛡️ 海關防禦 (小馬 ✕ 小米)

    Commander->>Router: 1. 下達操控指令 (例: "建立 3D 光源並算圖")
    Router->>Router: 2. 探測目標軟體通訊介面 (Port/COM/CLI)
    
    alt 探測成功且介面響應 (L1 正常)
        Router->>L1: 3a. 透過 commandPort 發送原生 Python/MEL 指令
        L1->>Target: 4a. 內核直接執行 (耗時 < 1ms)
        Target-->>L1: 5a. 回傳幾何物件 ID 與執行狀態
        L1-->>Router: 6a. 回傳結構化成果
    else L1 通訊逾時或無原生 API (觸發自動降級)
        Router->>Router: 3b. 捕獲逾時，啟動 Failover 降級至 L3 無頭模式
        Router->>L3: 4b. 叫起 mayapy/blender -b 背景批次腳本
        L3->>Target: 5b. 靜默子行程批次運算
        Target-->>L3: 6b. 輸出標準 FBX/渲染圖檔
        L3-->>Router: 7b. 回傳無頭執行日誌與輸出路徑
    else 軟體完全封閉且無 CLI (降級至 L4 視覺)
        Router->>L4: 3c. 截取螢幕畫面，VLM 識別按鈕座標
        L4->>Target: 4c. 模擬精確點擊與快捷鍵
        Target-->>L4: 5c. 偵測視窗渲染完成信號
        L4-->>Router: 6c. 回傳點擊驗證回執
    end

    Router->>Safety: 7. 提交執行產出至海關審計
    Safety->>Safety: 8. 稽核 50GB 顯存熔斷 ✕ ZDR 物理銷毀 0.00MB
    Safety-->>Commander: 9. 雙簽放行，呈交終端 3D 模型與渲染母帶！
```

---

## 🔄 圖三：動態通道探測與自癒降級狀態機圖 (State Diagram)

```mermaid
stateDiagram-v2
    [*] --> PROBING: 接收任務，啟動軟體通道探測

    state PROBING {
        [*] --> CHECK_L1: 探測 L1 Socket/COM 埠
        CHECK_L1 --> L1_READY: 響應 < 10ms
        CHECK_L1 --> CHECK_L2: 逾時 / 端口未開
        CHECK_L2 --> L2_READY: MCP 工具清單匹配
        CHECK_L2 --> CHECK_L3: 無 MCP 服務
        CHECK_L3 --> L3_READY: 找到 Headless 可執行二進制
        CHECK_L3 --> L4_READY: 僅具備 GUI 視窗
    }

    L1_READY --> EXECUTING_L1: 派發 Native 指令
    L2_READY --> EXECUTING_L2: 派發 MCP Tool Call
    L3_READY --> EXECUTING_L3: 派發 Headless Subprocess
    L4_READY --> EXECUTING_L4: 啟動視覺引導精確點擊

    EXECUTING_L1 --> HEALTH_CHECK: 執行監控
    EXECUTING_L2 --> HEALTH_CHECK
    EXECUTING_L3 --> HEALTH_CHECK
    EXECUTING_L4 --> HEALTH_CHECK

    state HEALTH_CHECK {
        [*] --> MEMORY_MONITOR: 監控顯存 (<= 50GB)
        MEMORY_MONITOR --> SUCCESS: 順利完工
        MEMORY_MONITOR --> MELTDOWN: 超標 > 50GB (立即物理熔斷)
        MEMORY_MONITOR --> CRASH_RETRY: 外部行程異常崩潰 (降級重試)
    }

    CRASH_RETRY --> PROBING: 降低優先級重探
    MELTDOWN --> ZDR_SCRUB: 釋放資源並報警
    SUCCESS --> ZDR_SCRUB: 物理銷毀行程記憶體 (0.00MB)
    ZDR_SCRUB --> [*]: 任務完成放行
```

---

## 🛡️ 圖四：安全邊界、50GB 熔斷與 ZDR 置零防禦圖 (Defense Diagram)

```mermaid
flowchart LR
    subgraph HostOS["🖥️ 外部操作系統環境 (Host OS / Target Apps)"]
        Maya["Autodesk Maya"]
        Blender["Blender 3D"]
        AutoCAD["AutoCAD"]
        FFmpeg["FFmpeg"]
    end

    subgraph OmniHandCore["🦾 PG-MOD-OMNI-HAND 超級手核心"]
        Router["動態路由與指令校驗"]
        Sanitizer["子行程注入消毒器 (Anti-Injection)"]
        Watchdog["顯存與進程看門狗 (50GB Hard Breaker)"]
    end

    subgraph ZDR_Vault["🧹 ZDR 物理置零裝甲 (0.00 MB)"]
        Pass1["第一程：0xAA 偽亂數覆寫進程 SHM 緩衝區"]
        Pass2["第二程：0x00 物理全零硬性清除"]
        Audit["SHA-256 驗證殘留精確 0.00 MB"]
    end

    OmniHandCore -->|安全消毒指令| HostOS
    HostOS -->|運行負載反饋| Watchdog
    Watchdog -->|超標或完成信號| ZDR_Vault
    Pass1 --> Pass2 --> Audit
```

---

## 📋 表一：全域軟體相容性、驅動方式與 ASIL-D 驗收指標大矩陣表

| 目標軟體名稱 | 推薦主通道 | 備用降級通道 | 驅動模組實體 | 帶隊主官 / 隊員 | 響應延遲指標 | ASIL-D 硬性檢核標準 |
| :--- | :---: | :---: | :--- | :--- | :---: | :--- |
| **Autodesk Maya 2024+** | **L1 (Socket)** | L3 (mayapy) | `maya_commandport_driver.py` | **Bob 2** (主官)<br>**小視** (隊員) | < 1.0 ms | Socket 連線保持率 99.99%，語法注入 0 漏洞 |
| **Blender 4.0+** | **L1 (bpy)** | L3 (blender -b)| `blender_py_driver.py` | **Bob 2** (主官)<br>**小視** (隊員) | < 0.5 ms | 內核腳本記憶體溢出 0 容忍，算圖完整度 100% |
| **AutoCAD 2024+** | **L1 (COM/.NET)**| L4 (視覺點擊)| `autocad_com_driver.py` | **小開** (主官)<br>**Bob 1** (隊員) | < 2.0 ms | 向量座標精度誤差 <= 0.001mm，空腳 100% 拋棄 |
| **FFmpeg 6.0+** | **L3 (Headless)**| L2 (MCP) | `ffmpeg_headless_pipeline.py`| **Bob 2** (主官)<br>**小通** (隊員) | 管線極速 | 1440P/60FPS 轉碼 0 掉幀，音訊邊界 50ms 平滑 |
| **Docker Engine** | **L1 (Socket)** | L3 (CLI) | `docker_engine_driver.py` | **小克** (主官)<br>**小雲** (隊員) | < 5.0 ms | 容器啟動延遲 <= 200ms，逃逸防禦 100% |
| **PostgreSQL / DB**| **L2 (MCP)** | L1 (Native) | `tools_database_mcp.py` | **小智** (主官)<br>**小克** (隊員) | < 3.0 ms | SQL 注入 (CWE-89) 攔截率 100%，唯讀約束生效 |
| **老舊封閉工業軟體** | **L4 (視覺點擊)**| 無 | `legacy_app_adapter.py` | **小視** (主官)<br>**小哨** (隊員) | 1.0~2.5 s | 座標防破框校準誤差 <= 1px，異常彈窗自動跳過 |
