# PHANTOM GRID :: ARIA TITAN (Level 3 核心中樞規格)
## SPEC_03_SCHEDULER_MANIFOLD :: 流形狀態機與核心調度器架構白皮書

> **文件版本**: v1.0.0-PROD  
> **所屬層級**: Level 3 (大腦協調層 / 核心調度中樞)  
> **負責單位**: 第一辦公室鍛造 ✕ 第二辦公室拓撲審查 ✕ 第三辦公室驗收  
> **保證等級**: ASIL-D 確定性安全等級 · 零拋出未捕獲例外 · 微秒級調度延遲  

---

### 一、 核心拓撲圖 (Mermaid Topo)

展示 L1/L2 原子幾何原語與非阻塞張量流，穿透 L3 AriaTitanScheduler 流形中樞，向上對接 L4 控制台與指揮所大腦之完整雙向控制面拓撲。

```mermaid
flowchart TD
    subgraph Level1_2["Level 1 & 2 :: 底層幾何與張量流"]
        L1_BUF["TitanDataBuffer / RingBuffer<br/>(原子化讀/寫/清 零拷貝記憶體)"]
        L1_RUST["Rust C-ABI 核心加速<br/>(Bellman-Ford / 熵 / 幾何微積分)"]
        L2_STREAM["非阻塞張量流 (Tensor Stream Engine)<br/>(行情/指令即時異步佇列)"]
    end

    subgraph Level3["Level 3 :: AriaTitanScheduler (核心調度中樞)"]
        SCHED["AriaTitanScheduler<br/>(全域時鐘 · 負載平衡 · 微秒派工)"]
        MSM["ManifoldStateMachine (流形狀態機)<br/>[STANDBY ➔ INGRESS ➔ COMPUTING ➔ AUDIT ➔ DISPATCHED]"]
        CURV["微分幾何曲率運算器 (Manifold Curvature Engine)<br/>(黎曼度規 g_ij · 截面曲率 κ · 收斂檢測)"]
        WAL["WAL 預寫日誌引擎 (Write-Ahead Logging)<br/>(零遺失快照 · 斷電回放無損復原)"]
        
        SCHED <--> MSM
        MSM <--> CURV
        MSM --> WAL
    end

    subgraph Level4["Level 4 :: 控制面與大腦介面"]
        L4_ORCH["TitanOrchestrator<br/>(自律四維專家閉環決策)"]
        L4_CLI["Cyber Command CLI<br/>(Zero-Shift 賽博終端看板)"]
        L4_API["外部事件與行情 Ingress (REST / SSE / WebSocket)"]
    end

    L1_BUF --> SCHED
    L1_RUST <--> CURV
    L2_STREAM --> SCHED
    SCHED <--> L4_ORCH
    SCHED <--> L4_CLI
    L4_API --> SCHED
```

---

### 二、 核心調度時序圖 (Mermaid Sequence)

描述自然語言請求或極速行情觸發時，狀態機躍遷、非阻塞張量流調度、WAL 預寫及安全響應全流程。

```mermaid
sequenceDiagram
    autonumber
    actor External as 行情源 / CLI 控制面 / 大腦
    participant Sched as AriaTitanScheduler (L3)
    participant MSM as ManifoldStateMachine
    participant Curv as 微分幾何曲率引擎 (Rust/Python)
    participant Buffer as Atomic Tensor Buffer (L1/L2)
    participant WAL as WAL 預寫日誌

    External->>Sched: submit_frame(payload) / trigger_event
    Sched->>Buffer: write(raw_tensor_data)
    Sched->>MSM: transition_to(INGRESS)
    MSM->>WAL: record_wal(INGRESS, payload_hash)
    MSM-->>Sched: state_ack(INGRESS)

    Sched->>MSM: transition_to(COMPUTING)
    MSM->>Curv: compute_manifold_curvature(series)
    Curv-->>MSM: return curvature(κ, metric_g, converged=True)
    MSM->>WAL: record_wal(COMPUTING, curvature_metrics)
    MSM-->>Sched: state_ack(COMPUTING)

    Sched->>MSM: transition_to(AUDIT_GATE)
    MSM->>MSM: check_safety_invariants(κ < threshold, asil_d_ok)
    MSM->>WAL: record_wal(AUDIT_GATE, audit_verdict)
    MSM-->>Sched: state_ack(AUDIT_GATE)

    Sched->>MSM: transition_to(DISPATCHED)
    MSM->>Buffer: update_dispatched_cache()
    MSM->>WAL: record_wal(DISPATCHED, dispatch_receipt)
    MSM-->>Sched: state_ack(DISPATCHED)

    Sched->>MSM: transition_to(STANDBY)
    MSM->>WAL: record_wal(STANDBY, cycle_completed)
    Sched-->>External: return DispatchResult(status="SUCCESS", latency_us, receipt)
```

---

### 三、 狀態躍遷與流形曲率狀態圖 (Mermaid State)

展示流形狀態機之嚴格確定性狀態躍遷，涵蓋微分幾何流形曲率收斂檢測、防護門禁與故障熔斷還原路徑。

```mermaid
stateDiagram-v2
    [*] --> STANDBY : 系統上電 / WAL 還原完成

    STANDBY --> INGRESS : 接收外部張量 / 行情幀
    STANDBY --> FAULT_RECOVERY : 檢測到異常硬體信號

    INGRESS --> COMPUTING : 張量校驗通過 (Schema & 零拷貝入隊)
    INGRESS --> FAULT_RECOVERY : 輸入損毀 / 格式投毒

    state COMPUTING {
        [*] --> Metric_Calculation : 計算黎曼度規 g_ij
        Metric_Calculation --> Curvature_Analysis : 測地線偏差與截面曲率 κ
        Curvature_Analysis --> Convergence_Check : 幾何曲率收斂性檢驗
        Convergence_Check --> [*] : 曲率收斂 |κ| <= κ_max
    }

    COMPUTING --> AUDIT_GATE : 曲率收斂且數值穩定
    COMPUTING --> FAULT_RECOVERY : 曲率發散 / 數值溢位 / 幾何奇點

    AUDIT_GATE --> DISPATCHED : ASIL-D 安全檢驗全綠 PASS
    AUDIT_GATE --> FAULT_RECOVERY : 熔斷觸發 / 門禁未通過

    DISPATCHED --> STANDBY : 派發成功，自動歸位待命
    DISPATCHED --> FAULT_RECOVERY : 下游通道阻塞 / 逾時

    FAULT_RECOVERY --> STANDBY : 故障隔離完成 · WAL 重新校準 · 安全復位
```

---

### 四、 終端控制面排版幾何防衛圖 (Mermaid Layout)

展示終端控制面嚴格邊界保護、CJK 全形雙寬動態對齊機制與零撕裂 (Zero-Shift) 排版網格。

```mermaid
graph TD
    subgraph TerminalGrid["80 / 120 欄固定終端顯示網格 (Zero-Shift Layout)"]
        subgraph TopBar["頂部雙域解耦標頭 (寬度 100% 垂直對齊)"]
            T_LEFT["[主標題域] PHANTOM GRID :: ARIA TITAN (寬 70%)"]
            T_SEP["│"]
            T_RIGHT["[時鐘與脈搏域] 2026-10-10 SAT 20:41 (寬 30%)"]
        end

        subgraph MainBody["主監控雙區塊 (動態 CJK 雙寬補償)"]
            M_STATE["流形狀態機即時狀態盤<br/>STATE: [COMPUTING]<br/>CURVATURE κ: +0.0142<br/>METRIC g: 1.0002"]
            M_BUFFER["原子緩衝區儀表板<br/>CAPACITY: 1000<br/>SIZE: 42<br/>THROUGHPUT: 15,000 fps"]
        end

        subgraph BottomBar["底部安全護城河 (Title Safe Guard > 110px / 4行)"]
            B_STATUS["[ASIL-D LOCK] 零未捕獲例外 · WAL 日誌同步率 100%"]
        end
    end
```

---

### 五、 全階段矩陣表 (狀態躍遷、硬體保護、超時熔斷、WAL 復原)

| 狀態 (State) | 允許的前驅狀態 | 允許的後繼狀態 | 微分幾何/硬體保護機制 | 逾時熔斷閾值 | WAL 預寫內容與災難還原措施 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **STANDBY** | `DISPATCHED`, `FAULT_RECOVERY` | `INGRESS`, `FAULT_RECOVERY` | 記憶體鎖定 (mlock)、休眠無能耗、通道待命 | 無 (待命狀態) | 記錄 `STANDBY_ENTER`、前一週期統計與狀態簽名 |
| **INGRESS** | `STANDBY` | `COMPUTING`, `FAULT_RECOVERY` | 記憶體邊界校驗、髒數據過濾、零拷貝緩衝指針寫入 | 5.0 ms | 記錄 `FRAME_INGRESS`、輸入雜湊值 (SHA-256)、時間戳 |
| **COMPUTING** | `INGRESS` | `AUDIT_GATE`, `FAULT_RECOVERY` | 黎曼幾何曲率計算、李代數投影、C-ABI 浮點除零防護 | 15.0 ms | 記錄 `CURVATURE_COMPUTED`、截面曲率 $\kappa$、度規係數 $g_{11}$ |
| **AUDIT_GATE** | `COMPUTING` | `DISPATCHED`, `FAULT_RECOVERY` | ASIL-D 確定性門禁、曲率穩定性斷言、反向注入攔截 | 2.0 ms | 記錄 `AUDIT_PASSED`、門禁驗收收據、安全特徵指紋 |
| **DISPATCHED** | `AUDIT_GATE` | `STANDBY`, `FAULT_RECOVERY` | 下游非阻塞派發、回調隔離、緩衝區快照固化 | 10.0 ms | 記錄 `DISPATCH_COMPLETE`、交付票據 (PG-RECEIPT)、派工耗時 |
| **FAULT_RECOVERY** | 任一狀態 (緊急躍遷) | `STANDBY` | 異常單向隔離、硬體重設、記憶體零污染清理 | 50.0 ms | 記錄 `FAULT_TRIPPED`、故障上下文、斷電無損重播點更新 |

---

### 六、 架構合規與交付規範
1. **純 Python 標準庫自洽**: 即使缺乏外部第三方依賴或無 C 編譯器，純 Python 內建模組均可無損全速運行並達到微秒級響應。
2. **Rust C-ABI 動態加速**: 偵測到 `phantom_titan_rust_core.dll` 時，自動啟用 CTypes 極速橋接，解鎖原生微秒算力。
3. **WAL 斷電自癒保證**: 任何異常斷電重啟後，WAL 日誌即刻無損回放至最近確定性狀態點，杜絕狀態撕裂。
