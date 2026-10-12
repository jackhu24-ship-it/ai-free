# PHANToM GRID :: 頂層架構白皮書與規格書 (Spec Sheet)
## 模組 A：Phantom_NCCL_DualStream_Scheduler（多卡/雙流極限並行調度算子）

---

### 一、頂層架構白皮書先行 ——「四圖一表」

#### 圖一：系統總體架構與拓撲圖 (graph TD)
```mermaid
graph TD
    IngressQueue["Phase 1: Ingress Task Queue (高頻請求隊列 / 反壓裁決)"] -->|分塊檢驗| MemoryPool["Phase 2: Staging PinnedHostMemoryPool (頁鎖定環形記憶體池)"]
    
    subgraph Dual_Stream_Scheduler_Core["雙流極限交疊調度中樞 (DualStream & NCCL Core)"]
        MemoryPool -->|Stream A: 非阻塞 DMA 拷貝| StreamA["Stream A: Host Pinned Staging (預分塊拷貝 / 流水線前移)"]
        StreamA -->|cudaEventRecord| StageEvent["CUDA Event: stage_ready_event (無鎖死事件旗標)"]
        
        StageEvent -->|cudaStreamWaitEvent| StreamB["Stream B: Compute / Multi-GPU NCCL Kernel (算子調度)"]
        StreamB -->|多卡環形通訊| NCCLEngine["NCCL Ring All-Reduce / Triton 測地曲率計算"]
        NCCLEngine -->|cudaEventRecord| DoneEvent["CUDA Event: compute_done_event (計算完成事件)"]
    end
    
    DoneEvent --> Phase4Gov["Phase 4: Governance 回收管線與零死鎖審計"]
    Phase4Gov -->|釋放塊回池| MemoryPool
    Phase4Gov -->|吞吐與延遲存證| TelemetryEgress["Egress Queue / 實時遙測看板 (4,000+ TPS)"]
```

#### 圖二：全生命週期時序互動流向圖 (sequenceDiagram)
```mermaid
sequenceDiagram
    autonumber
    actor Dispatcher as 任務分發器 (PipelineTask Ingress)
    participant Pool as PinnedMemoryPool (頁鎖定內存池)
    participant StreamA as CUDA Stream A (Staging)
    participant SyncEvent as CUDA Event (Stage/Done)
    participant StreamB as CUDA Stream B (Compute/NCCL)
    participant Egress as 輸出與治理引擎 (Governance)

    Dispatcher->>Pool: allocate(tokens, timeout=5.0s)
    Pool-->>Dispatcher: 借出專屬 PinnedHostMemoryBlock
    Dispatcher->>StreamA: 非阻塞異步拷貝 H2D (DMA Prefetch)
    StreamA->>SyncEvent: cudaEventRecord(stage_ready_event)
    Note over StreamA,StreamB: 雙流異步交疊：Stream A 前移不占用 Compute 核心
    StreamB->>SyncEvent: cudaStreamWaitEvent(stage_ready_event)
    StreamB->>StreamB: 執行推論/Triton Fused Kernel 與多卡 NCCL All-Reduce
    StreamB->>SyncEvent: cudaEventRecord(compute_done_event)
    SyncEvent-->>Egress: 通知計算收斂完成 (Zero Deadlock)
    Egress->>Pool: free(block) 歸還頁鎖定內存塊 (條件變量喚醒)
    Egress-->>Dispatcher: 發出單步延遲指標與張量結果
```

#### 圖三：動態數值與阻尼狀態轉移圖 (stateDiagram-v2)
```mermaid
stateDiagram-v2
    [*] --> POOL_READY: 初始化 Pinned 頁鎖定內存池 (PoolSize=16)
    POOL_READY --> STAGING_DMA: 收到任務請求，分配記憶體塊
    
    STAGING_DMA --> EVENT_SYNCHRONIZED: Stream A 完成 H2D 拷貝並記錄事件
    STAGING_DMA --> BACKPRESSURE_WAIT: 內存池暫時耗盡 (觸發條件變量等待)
    BACKPRESSURE_WAIT --> STAGING_DMA: 釋放回調喚醒 (反壓自癒)
    
    EVENT_SYNCHRONIZED --> COMPUTE_PARALLEL: Stream B 捕獲事件並發動算子
    COMPUTE_PARALLEL --> NCCL_ALLREDUCE: 觸發跨卡多節點環形規約
    
    NCCL_ALLREDUCE --> BLOCK_RECYCLED: 計算完成，寫入 Egress 隊列
    NCCL_ALLREDUCE --> TIMEOUT_CIRCUIT_BREAK: 耗時 > 50ms 觸發熔斷防衛
    
    TIMEOUT_CIRCUIT_BREAK --> FALLBACK_SINGLE_STREAM: 降級為同步單流執行
    BLOCK_RECYCLED --> POOL_READY: 內存塊回收，回歸待命
```

#### 圖四：安全邊界、顯存熔斷與幾何防護隔離圖 (graph LR)
```mermaid
graph LR
    subgraph Thresholds["調度防禦臨界邊界"]
        T1["單步端到端延遲: T ≤ 5.0 ms"]
        T2["顯存水位警戒線: VRAM ≤ 85.0%"]
        T3["死鎖容忍度: 0 Deadlock (Condition Variable + Timeout)"]
        T4["記憶體殘留與洩漏: 0 洩漏 (RAII Pool Guaranteed)"]
    end
    
    subgraph Enforcement["防護與熔斷單元"]
        T1 -->|超標警戒| CircuitBreaker["50ms 硬超時快速熔斷中斷"]
        T2 -->|水位告警| BackpressureGate["反壓閘門拒收新請求，優先前移"]
        T3 -->|鎖超時| ThreadInterrupt["強制釋放條件變量並拋出 MemoryError"]
        T4 -->|回收校驗| ZeroLeakAudit["RAII 引用計數核驗與純零銷毀"]
    end
```

#### 表一：系統資源調配、臨界邊界與防禦矩陣表
| 階段 (Phase) | 核心監控指標 | 正常規格 (Normal Spec) | 自動防護動作 (Auto Defense) | Fallback 逃生路徑 |
|---|---|---|---|---|
| **Phase 1: Ingress** | 隊列長度與任務到達率 | 隊列容量 $\le 64$，到達率 $\le 5,000\text{ TPS}$ | 超出容量啟用反壓阻塞或快速拒絕 | 拒絕非關鍵任務並發出警告日誌 |
| **Phase 2: Staging** | Pinned 記憶體池借出狀態 | 記憶體塊使用率 $\le 80\%$ (16 塊池) | 啟用 `threading.Condition` 阻塞反壓等待 | 逾時 5.0s 拋出 `MemoryError` 阻斷崩潰 |
| **Phase 3: Compute** | Stream B 算子與跨卡 NCCL | 算子時延 $\le 2.0\text{ ms}$，無 CUDA 鎖死 | 50ms 超時硬指標中斷機制 | 平滑退化至 CPU / NumPy 單流計算 |
| **Phase 4: Governance** | 記憶體塊回收與零殘留 | 借出計數歸零，無內存洩漏 | 垃圾回收掛鉤強行清理孤兒塊 | 重置記憶體池結構體並重新初始化 |

---

### 二、規格合約 (Specification Contract)
- **模組名稱**：`Phantom_NCCL_DualStream_Scheduler`
- **所屬領域**：多卡極限並行調度、頁鎖定記憶體流水線前移與非同步雙流事件交疊中樞 (Dual-Stream Pipeline & Multi-GPU NCCL Orchestration)
- **核心輸入協定 (Input Contract)**：
  - `tokens`: 整數 Token 序列列表 (`List[int]`)
  - `vram_watermark`: 顯存水位限制 (預設 `0.35` ~ `0.85`)
  - `device_ids`: 多卡 GPU 裝置列表 (預設 `[0, 1]` 或 CPU 模擬裝置)
- **核心輸出協定 (Output Contract)**：
  - `status`: `"STREAM_SUCCESS_COMPLETED"`
  - `latencies`: 包含 `staging_latency_ms`, `compute_latency_ms`, `total_pipeline_ms`
  - `stream_event_synced`: 布林值確認事件握手成功
  - `zero_deadlock_verified`: 零死鎖驗證旗標
  - `memory_block_recycled`: 內存塊回收確認
