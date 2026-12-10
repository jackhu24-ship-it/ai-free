# PHANTOM GRID :: ARIA TITAN (Level 2/3 計算與硬體執行面規格)
## SPEC_04_RUST_COMPUTE_PLANE :: 零拷貝張量流與硬體安全執行面白皮書

> **文件版本**: v1.0.0-PROD  
> **所屬層級**: Level 2/3 (硬體執行面 ✕ 零拷貝張量流 ✕ 安全熔斷中樞)  
> **指導統帥**: 🎖️ 霸丸總指揮官 Jack Hu (Solo Architect)  
> **執行單位**: 第三辦公室落地工廠全權承攬 (RULE 49 實裝)  
> **安全保證**: ASIL-D 確定性安全等級 · ZDR (Zeroization Destruction) 物理銷毀 · 零記憶體外洩  

---

### 一、 系統總體拓撲圖 (System Topology)

展示 Python 協調層、Unsafe C-ABI / PyO3 零拷貝橋接邊界、底層硬體運算面、以及 VRAM / NaN 安全防衛熔斷電路之完整邊界拓撲。

```mermaid
graph TD
    subgraph Host_Python_Boundary [PHANToM Python Orchestrator]
        A[Inference Request] --> B[_phase1_ingress: Tokenizer & Shape Check]
        B --> C[_phase2_staging: Pinned Host Memory]
    end

    subgraph FFI_Boundary [PyO3 / Unsafe C-ABI Bridge]
        C -->|Zero-Copy Pointer Transfer| D[Rust Bridge Core: Candle / llama-cpp-rs]
    end

    subgraph Hardware_Execution [Compute & Memory Plane]
        D --> E{Hardware Dispatch}
        E -->|CUDA / Metal| F[Triton Custom Kernels / GPU SRAM]
        E -->|AVX512 / Neon| G[Rust Native SIMD Engine]
        F --> H[Tensor Ring Buffer]
        G --> H
    end

    subgraph Governance_Circuit [Safety & Circuit Breaker]
        H --> I[_phase4_governance: VRAM Sentry & Guard]
        I -->|OOM / NaN Detected| J[Trip Wire: ZDR Physical Wipe]
        I -->|Nominal Output| K[Clean Output Tokens / Embeddings]
    end
```

---

### 二、 全生命週期時序圖 (Lifecycle Sequence)

描述從調度請求開始，經過輸入形狀校驗、頁鎖定內存配置、零拷貝指標借用、雙流非同步排程、到哨兵熔斷檢驗之完整 11 步生命週期。

```mermaid
sequenceDiagram
    autonumber
    actor Caller as Pipeline Runner
    participant Ingress as Phase 1: Ingress & Validation
    participant Staging as Phase 2: Staging Buffer
    participant RustBridge as Rust Native Engine (Candle)
    participant GPU as Triton GPU SRAM
    participant Gov as Phase 4: Sentry & ZDR

    Caller->>Ingress: dispatch(prompt_tokens, kv_cache_ptrs)
    Ingress->>Ingress: 幾何形狀驗證 & 權限校驗
    Ingress->>Staging: 鎖定頁內存 (Pinned Memory Staging)
    Staging->>RustBridge: FFI 傳遞指標 (Zero-Copy Borrow)
    RustBridge->>GPU: 雙流非同步排程 (Compute + D2D Stream)
    GPU-->>RustBridge: 返回隱藏層 / Logits
    RustBridge-->>Gov: 輸出張量指針
    Gov->>Gov: 顯存邊界檢查 & 熔斷審計 (NaN/Inf Sentry)
    alt 異常或記憶體越界
        Gov->>Gov: 觸發 ZDR 物理覆寫 (0xAA/0x55 Zeroing)
        Gov-->>Caller: 拋出 CircuitBreakerException
    else 通過檢驗
        Gov-->>Caller: 返回解碼結果 (Verified Tokens)
    end
```

---

### 三、 動態數值與阻尼狀態圖 (State Machine & Damping)

定義狀態機核心生命躍遷：`Idle` ➔ `IngressAudit` ➔ `KVAllocated` ➔ `ComputeDispatched`，並嚴格監控顯存水位（>90%）與數值爆炸，確保隨時可切換至 `ZDR_Evacuation` 物理清空回歸原點。

```mermaid
stateDiagram-v2
    [*] --> Idle: 核心初始化完成
    
    Idle --> IngressAudit: 收到推論請求
    IngressAudit --> KVAllocated: 幾何矩陣校驗通過
    IngressAudit --> Quarantined: Token 序列或維度越界

    KVAllocated --> ComputeDispatched: Pinned Memory 指針鎖定
    
    state ComputeDispatched {
        [*] --> WarmStream: 載入 KV Cache
        WarmStream --> KernelExec: Triton / SIMD 算子計算
        KernelExec --> LogitInspect: 檢查數值分佈
    }

    ComputeDispatched --> VRAMExhaustion: 顯存超過水位閥值 (>90%)
    ComputeDispatched --> AnomalyDetected: 檢測到 NaN / Inf 梯度爆炸
    ComputeDispatched --> OutputReady: Logits 數值收斂正常

    VRAMExhaustion --> ZDR_Evacuation: 觸發熔斷阻尼降級
    AnomalyDetected --> ZDR_Evacuation: 執行物理清空
    Quarantined --> ZDR_Evacuation: 隔離區清空

    ZDR_Evacuation --> Idle: 內存重置歸零完成
    OutputReady --> Idle: 輸出結果移交完成
```

---

### 四、 安全邊界與顯存熔斷圖 (Security & Circuit Breaker)

顯存監控硬邊界、即時檢驗哨兵與 ZDR 物理防禦矩陣聯動拓撲。一旦越過 90% 硬水位或檢測到非有限數值（NaN/Inf），微秒級觸發硬中斷與 `0x00`/`0xAA` 覆寫。

```mermaid
graph LR
    subgraph Hard_VRAM_Boundaries [顯存監控硬邊界]
        M1[總顯存容量: 100%]
        M2[預警水位: 80% Buffer Warning]
        M3[熔斷極限: 90% Hard Cutoff]
    end

    subgraph Dynamic_Inspection [即時檢驗哨兵]
        S1[NaN / Inf 數值偵測]
        S2[指標溢位 / UAF 防護]
        S3[KV-Cache 碎裂率監控]
    end

    subgraph ZDR_Action_Matrix [ZDR 物理防禦矩陣]
        Z1[中斷 CUDA 流]
        Z2[0x00 物理覆寫 SRAM/DRAM]
        Z3[釋放 FFI 句柄]
        Z4[寫入 Git Audit Log]
    end

    M3 -->|超過硬水位| Z1
    S1 -->|數值發散| Z1
    S2 -->|違法借用| Z1
    Z1 --> Z2 --> Z3 --> Z4
```

---

### 五、 全階段資源調配與防禦矩陣表

| 階段名稱 | 核心職責 | 輸入/輸出張量契約 | 記憶體/SRAM 預算 | 防禦與熔斷策略 |
| :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | 輸入清洗、Prompt Token 編碼、維度契約校驗 | In: `List[int]`<br>Out: `Tensor[B, S] (i64)` | Host RAM: $< 16\text{ MB}$ | 長度超過上下文窗口即時截斷並拋出邊界警報 |
| **Phase 2: Staging** | 頁鎖定內存配置、KV Cache 預分配、FFI 指針借用 | In: `Tensor[B, S]`<br>Out: `RawPtr (uintptr_t)` | Pinned Host RAM: 固定配置池 | 嚴格防範 Use-After-Free，單一 Token 槽位獨占借用 |
| **Phase 3: Compute** | Rust Native / Candle + Triton 自研算子混合推論 | In: `RawPtr`<br>Out: `Tensor[B, 1, V] (f16/bf16)` | GPU VRAM: 峰值不超過 $85\%$ | 非同步雙流監控，核心超時 ($>500\text{ms}$) 強制中斷 |
| **Phase 4: Governance** | 顯存水位哨兵、NaN/Inf 掃描、ZDR 物理覆蓋銷毀 | In: `Tensor[B, 1, V]`<br>Out: Clean Tokens | 靜態保留銷毀緩衝區: $64\text{ MB}$ | 水位線破 $90\%$ 即時觸發硬熔斷，多輪覆寫歸零內存 |

---

### 六、 規格軌 (Spec Sheet): 底層張量簽名與 C-ABI 契約

#### 1. C-ABI 介面定義：
```c
// 1. 初始化推論上下文 (加載二進位權重，返回非零上下文句柄)
int32_t phantom_rust_inference_init(const char* model_path, uintptr_t* ctx_handle);

// 2. 前向推論與 Attention 計算 (零拷貝傳遞，輸出嚴格 64-byte 對齊)
int32_t phantom_rust_forward(uintptr_t ctx_handle, const int64_t* token_ids, size_t seq_len, float* out_logits, size_t vocab_size);

// 3. ZDR 物理銷毀覆寫 (0xAA -> 0x55 -> 0x00 多輪覆寫歸零，清除殘留)
int32_t phantom_rust_zdr_destroy(uintptr_t ctx_handle);
```

#### 2. 記憶體契約 (Memory Contracts & Invariants)：
- **Token 輸入契約**：`Tensor[1, S] (int64_t)`，來源於 Host Pinned Memory（頁鎖定記憶體池），以指標借用（Pointer Borrow）方式實現真正零拷貝傳遞。
- **Logits 輸出契約**：`Tensor[1, 1, V] (float32)`，嚴格對齊 64-byte 硬體快取行（Cache-Line Aligned），消除記憶體偽共享（False Sharing）。
- **異常阻尼機制**：數值溢位、NaN/Inf 發散或顯存水位突破 90% 警戒線時，C-ABI 介面強制返回非零錯誤碼（如 `-5`、`-9`），並同步觸發 ZDR 物理覆寫歸零！

---

### 七、 代碼軌 (Production Code) 與實體落盤規範
- **代碼軌標準**：Rust Native 零拷貝 FFI 核心 ＋ Python 四階段 Runner 骨幹（`_phase1_ingress` 至 `_phase4_governance`），無任何偽代碼，自帶單元斷言！
- **工程落盤路徑**:
  - `src/lib.rs` (C-ABI 簽名、Attention MatMul、Sentry 哨兵、ZDR 物理覆寫)
  - `lifecycle_runner.py` (Phase 1 ~ Phase 4 完整端到端呼叫鏈)
  - `07_Tests_混沌驗收/test_compute_plane_lifecycle.py` (單元斷言與 1,500 次混沌壓測)

