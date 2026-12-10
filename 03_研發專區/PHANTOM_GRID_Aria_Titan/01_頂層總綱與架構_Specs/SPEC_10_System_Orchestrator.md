# PHANToM Grid 技術白皮書：system-orchestrator
模組代號 : PG-MOD-10-ORCH
架構階層 : 04_功能模組庫_Level2_Modules/system_orchestrator/ / 01_頂層總綱與架構_Specs
上游依賴 : 4d-spatiotemporal-anchor (PG-MOD-01), dynamic-physics-critic (PG-MOD-04), ppm-redundancy-vault (PG-MOD-08), teleprompter-visualizer (PG-MOD-09)

---

## 圖一：系統總體拓撲圖 (System Topology)

```mermaid
graph TD
    subgraph Level2_Core_Engines["核心運算模組庫 (Level-2 Worker Modules)"]
        M1["PG-MOD-01: 4D 時空錨定點<br/>(4D Spatial-Temporal Anchor)"]
        M4["PG-MOD-04: 物理 Critic 評估<br/>(Dynamic Physics Critic)"]
        M8["PG-MOD-08: PPM 冗餘保險庫<br/>(PPM Redundancy Vault)"]
        M9["PG-MOD-09: 3D 視覺化與提詞器<br/>(Teleprompter Visualizer)"]
    end

    subgraph Orchestrator_Core["PG-MOD-10: 全系統調度核心 (Orchestrator Microkernel)"]
        direction TB
        IPC_Bus["無鎖零拷貝 IPC 事件總線<br/>(Lock-free Shared Ring Bus)"]
        Sync_Hub["CUDA Event 交叉同步樞紐<br/>(Cross-Stream Event Barrier)"]
        Watchdog["全局看門狗與心跳檢測<br/>(ASIL-D Liveness Watchdog)"]
        Priority_Scheduler["微秒級優先序排程器<br/>(RT-Preemptive Dispatcher)"]
    end

    subgraph Governance_Sinks["系統治理與降級閘門 (Governance Sinks)"]
        Degrade_Controller["動態節流與降級控制器<br/>(Damping & FPS Throttler)"]
        ZDR_Poison_Gate["ZDR 毒丸物理熔斷中樞<br/>(Emergency Poison Pill)"]
        Audit_Store["不可篡改 Merkle 審計日誌<br/>(Git Audit Ledger)"]
    end

    M1 <-->|DMA / Event Handle| IPC_Bus
    M4 <-->|DMA / Event Handle| IPC_Bus
    M8 <-->|Heartbeat & Hash| IPC_Bus
    M9 <-->|Frame Sync Handle| IPC_Bus

    IPC_Bus --> Priority_Scheduler
    Priority_Scheduler --> Sync_Hub
    Sync_Hub --> Watchdog

    Watchdog -.->|延遲震盪 > 16.6ms| Degrade_Controller
    Watchdog -.->|死鎖/心跳超時 > 50ms| ZDR_Poison_Gate
    Watchdog -->|Tick Hash| Audit_Store
```

## 圖二：全生命週期時序圖 (End-to-End Lifecycle Sequence)

```mermaid
sequenceDiagram
    autonumber
    participant ORCH as 調度器核心 (MOD-10)
    participant M1 as 4D錨定 (MOD-01)
    participant M4 as 物理Critic (MOD-04)
    participant M8 as 安全保險庫 (MOD-08)
    participant M9 as 視覺提詞 (MOD-09)
    participant ZDR as ZDR 毒丸閘門

    Note over ORCH,M9: [週期啟動 Tick N (16.66ms Budget)]
    ORCH->>ORCH: 發佈 Tick 廣播信號 (Lock-Free Sequence Barrier)
    
    par 模組並行計算與事件發布
        ORCH->>M1: 觸發幾何幀計算 (CUDA Stream A)
        M1-->>ORCH: 發出幾何張量 Ready Event
    and
        ORCH->>M4: 觸發物理殘差解算 (CUDA Stream B)
        M4-->>ORCH: 發出物理擾動 Ready Event
    and
        ORCH->>M8: 觸發狀態雜湊校驗
        M8-->>ORCH: 提交 Merkle 快照
    end

    ORCH->>ORCH: CUDA Event Cross-Sync (等待幾何與物理雙流抵達)
    ORCH->>M9: 調度渲染幀合成 (提交統一時空數據包)
    M9-->>ORCH: 畫面 Present 完成與 V-Sync 翻轉

    alt 偵測到任何模組未於 50ms 內響應 (死鎖判定)
        ORCH->>ZDR: 觸發硬體級毒丸熔斷 (Trigger Poison Pill)
        ZDR->>M1: 強制復位並銷毀顯存
        ZDR->>M4: 中斷線程池並清除佇列
        ZDR->>M9: 降級至純文字 ASCII 模式並擦除緩衝
        ZDR-->>ORCH: 寫入死鎖診斷 Crash Dump
    end
```

## 圖三：動態數值與阻尼狀態圖 (State Dynamics & Damping Control)

```mermaid
stateDiagram-v2
    [*] --> BootStrap: 記憶體環初始化 / 註冊所有模組 Handle
    
    BootStrap --> SynchronizedCycle: 握手成功 (All Heartbeats Alive)

    state SynchronizedCycle {
        [*] --> CollectEvents
        CollectEvents --> CrossStreamBarrier: 全事件準時到齊 (< 12ms)
        CrossStreamBarrier --> DispatchFrame: 提交 MOD-09 繪製
        DispatchFrame --> [*]
    }

    SynchronizedCycle --> DegradedThrottle: 抖動警告 (單幀延遲 > 16.6ms)

    state DegradedThrottle {
        [*] --> ClampPriority
        ClampPriority --> InjectDamping: 啟用 1.35x 動態物理阻尼
        InjectDamping --> [*]
    }

    DegradedThrottle --> SynchronizedCycle: 系統延遲回落 (< 12ms)
    
    SynchronizedCycle --> EmergencyPoisonPill: 模組響應超時 (Heartbeat > 50ms)
    DegradedThrottle --> EmergencyPoisonPill: 連續 3 幀 ASIL-D 邊界崩潰

    state EmergencyPoisonPill {
        [*] --> TerminateWorkers
        TerminateWorkers --> BitwiseScrubAll: 全系統共享記憶體寫入 0xAA -> 0x00
        BitwiseScrubAll --> FreezeConsole: 鎖定安全黑屏控制台
    }

    EmergencyPoisonPill --> [*]: 系統安全熔斷終止
```

## 圖四：安全邊界與顯存熔斷圖 (Security Boundary & Memory Circuit Breaker)

```mermaid
graph LR
    subgraph Ring_Buffer_Domain["微內核共享記憶體域 (Zero-Copy Ring Shm)"]
        Queue_Fast["高優先序事件環 [4 MB Lock-free]"]
        Queue_Data["張量指標交換環 [16 MB Pinned]"]
    end

    subgraph Latency_Watchdog_Boundary["延遲監控硬指標警戒區 (ASIL-D Watchdog)"]
        Normal_Zone["綠區: 正常調度週期<br/>Tick < 12.0 ms"]
        Throttle_Zone["黃區: 動態降級調度<br/>12.0 ms <= Tick <= 16.6 ms"]
        Poison_Zone["紅區: 硬死鎖判定<br/>Tick > 50.0 ms"]
    end

    subgraph Poison_Pill_Action["毒丸熔斷防禦架構 (Hardware Fail-Safe)"]
        Shm_Zero["IPC 共享顯存清零"]
        Kill_Worker["孤立 Worker 進程物理終結"]
        Halt_State["ASIL-D 停機存證"]
    end

    Queue_Fast --> Normal_Zone
    Queue_Data --> Normal_Zone

    Normal_Zone -->|負載突增| Throttle_Zone
    Throttle_Zone -->|超時未緩解| Poison_Zone

    Poison_Zone -->|非遮蔽信號 NMI| Poison_Pill_Action
    Poison_Pill_Action --> Shm_Zero
    Poison_Pill_Action --> Kill_Worker
    Poison_Pill_Action --> Halt_State
```

---

### 表一：系統資源調配、臨界邊界與防禦矩陣表

| 階段別 (Phase) | 核心監測指標 | 標稱安全區間 (Nominal) | 臨界溢出閾值 (Critical Limit) | 觸發防禦機制與熔斷動作 (Defense Policy) | 降級模式狀態 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress**<br/>事件採集與入隊 | **IPC 事件總線延遲**<br/>(`ipc_event_latency_us`) | $\le 250\text{ }\mu\text{s}$ | **$> 800\text{ }\mu\text{s}$**<br/>(隊列堵塞) | 立即啟用隊列背壓截斷 (Drop Stale Events)，重置環形讀寫指標，優先保障 MOD-08 安全心跳。 | 丟棄歷史非關鍵事件 |
| **Phase 1: Ingress**<br/>模組存活檢測 | **心跳信號間隔**<br/>(`module_heartbeat_ms`) | $16.6\text{ ms}$ (60 FPS) | **$> 50.0\text{ ms}$**<br/>(Worker 死鎖) | 判定模組硬死鎖，非遮蔽中斷 (SIGBUS/KILL) 物理重啟單元進程，阻斷向 MOD-09 傳遞髒數據。 | 隔離受損 Worker |
| **Phase 2: Staging**<br/>跨流資源對齊 | **CUDA Event 等待時延**<br/>(`cuda_event_wait_ms`) | $\le 2.5\text{ ms}$ | **$> 6.0\text{ ms}$**<br/>(GPU 流同步超時) | 解除硬體等待阻斷，強制以最近一幀有效幾何姿態推入緩衝，防止整個調度管線停滯。 | 重複前幀幾何快照 |
| **Phase 2: Staging**<br/>調度共享記憶體 | **IPC 共享記憶體佔用**<br/>(`shm_allocated_mb`) | $\le 128\text{ MB}$ | **$> 256\text{ MB}$**<br/>(顯存/記憶體洩漏) | 凍結新增 IPC 分配請求，強制執行即時 GC 回收，切換至直接指針傳遞模式。 | 停用動態隊列緩衝 |
| **Phase 3: Compute**<br/>全局調度排程 | **總管線調度週期**<br/>(`total_pipeline_tick_ms`) | $16.6\text{ ms}$ (60.0 FPS) | **$> 20.0\text{ ms}$**<br/>(整體幀率跌破 50) | 全域廣播動態阻尼係數 $1.35\times$，通知 MOD-09 暫停 3D 即時旋轉，MOD-04 降採樣物理約束。 | 系統全域節流運轉 |
| **Phase 4: Governance**<br/>ASIL-D 與毒丸銷毀 | **全域死鎖不可逆指標**<br/>(`unrecoverable_deadlock`) | 0 (正常運行) | **$\ge 1$**<br/>(不可恢復故障) | 觸發毒丸熔斷 (Emergency Poison Pill)：執行 0xAA/0x00 物理覆寫清零共享內存，保存 Crash Merkle Hash。 | 系統物理關閉停機 |