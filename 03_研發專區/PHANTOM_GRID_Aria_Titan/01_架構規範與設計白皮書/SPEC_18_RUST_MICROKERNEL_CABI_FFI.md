---

專案位置**：`03_研發專區/PHANTOM_GRID_Aria_Titan/`
> **法定落款**：`[ RATIFIED & CO-SIGNED BY 🎖️ COMMANDER JACK HU ✕ 👩‍💼 EXECUTIVE SECRETARY XIAOMI ]`
> **立憲標準**：§3.5 航母立憲 ✕ Rule 54 抽屜立憲 ✕ C-ABI 原生穿透 ✕ 零拷貝記憶體守衛

---

### 📂 模組實體檔案結構樹狀圖 (方案 A: 架構抽屜宣告)

```text
G:\我的雲端硬碟\260803_opencode\03_研發專區\PHANTOM_GRID_Aria_Titan\
│
├── 01_架構規範與設計白皮書\
│   └── SPEC_18_RUST_MICROKERNEL_CABI_FFI.md    # 👈 本規格白皮書 (SSOT 真身)
│
├── 02_Level0_原語元素層\
│   └── rust_kernel\                             # Rust 原生微內核專案
│       ├── Cargo.toml                           # cdylib 編譯設定
│       └── src\lib.rs                           # SIMD 四元數與點雲算子源碼
│
├── 04_功能模組庫_Level2_Modules\
│   └── rust_sram_bridge.py                      # Python ctypes C-ABI 零拷貝驅動橋
│
└── 07_混沌門禁與驗收_Level5_Tests\
    └── test_rust_cabi_zero_copy.py              # C-ABI 邊界與數值驗收測試
```

### 圖一：系統總體架構與拓撲圖 (System Topology)

```mermaid
graph TD
    subgraph Host_Memory["[Python 宿主記憶體區塊]"]
        IN_BUF["連續浮點緩衝區 (Input Buffer)<br/>(ctypes POINTER(c_float))"]
        OUT_BUF["預分配輸出緩衝區 (Output Buffer)<br/>(Zero-Allocation Borrow)"]
    end

    subgraph CABI_Bridge["[Level 0: C-ABI 零拷貝穿透橋]"]
        FFI_GATE["rust_sram_bridge.py<br/>(動態庫加載 phantom_sram_core.dll)"]
    end

    subgraph Rust_Kernel["[Rust CDYLIB 原生微內核]"]
        VALIDATOR["指針空值與長度防禦門禁 (ptr_check)"]
        SIMD_QUAT["SIMD 四元數連續單位化內核<br/>(normalize_quaternions)"]
        INPLACE_PROJ["點雲原位投影內核<br/>(project_points_in_place)"]
    end

    subgraph ZDR_Vault["[ZDR 物理記憶體審計]"]
        HEAP_SENTINEL["堆內存洩漏檢測器<br/>(殘留量嚴格 = 0.000000 MB)"]
    end

    IN_BUF --> FFI_GATE
    OUT_BUF --> FFI_GATE
    FFI_GATE --> VALIDATOR
    VALIDATOR --> SIMD_QUAT
    VALIDATOR --> INPLACE_PROJ
    SIMD_QUAT --> HEAP_SENTINEL
    INPLACE_PROJ --> HEAP_SENTINEL

```

### 圖二：全生命週期時序互動流向圖 (sequenceDiagram)

```mermaid
sequenceDiagram
    autonumber
    actor Py as Python Host 調度器
    participant Bridge as C-ABI FFI 驅動橋
    participant Rust as Rust SIMD 原生內核
    participant Sentinel as ZDR 記憶體哨兵

    Py->>Bridge: 傳入預分配緩衝區裸指針 (in_ptr, out_ptr, count)
    Bridge->>Rust: C-ABI 直接呼叫 (unsafe extern "C")
    Rust->>Rust: 驗證指針非空且邊界對齊
    
    alt 數值合法且無 NaN/Inf
        Rust->>Rust: 原位執行 SIMD 幾何運算並寫入 out_ptr
        Rust-->>Bridge: 回傳狀態碼 0 (SUCCESS)
    else 檢測到非法指針或異常浮點
        Rust-->>Bridge: 立即中斷並回傳狀態碼 (-1: 空指針, -2: NaN/Inf)
        Bridge->>Py: 拋出 ASIL-D 硬熔斷異常
    end

    Bridge->>Sentinel: 執行 gc.collect() 審計堆內存
    Sentinel-->>Py: 斷言記憶體殘留量 = 0.000000 MB

```

### 圖三：動態數值與阻尼狀態轉移圖 (stateDiagram-v2)

```mermaid
stateDiagram-v2
    [*] --> MEMORY_ACQUIRE: 預分配宿主平滑緩衝區
    MEMORY_ACQUIRE --> CABI_PINNED: 鎖定指針生命週期
    
    state CABI_PINNED {
        [*] --> PTR_CHECK
        PTR_CHECK --> NAN_INF_GUARD: 指針非空且對齊
        NAN_INF_GUARD --> SIMD_TRANSFORM: 浮點數值在合法區間內
        PTR_CHECK --> PANIC_TRIP: 檢測到空指針 (回傳 -1)
        NAN_INF_GUARD --> PANIC_TRIP: 檢測到 NaN / Inf (回傳 -2)
    }

    CABI_PINNED --> MEMORY_RELEASE: SIMD 運算成功交付
    PANIC_TRIP --> [*]: 觸發硬熔斷抱閘
    MEMORY_RELEASE --> [*]: 進入 ZDR 物理銷毀審計 (0.0 MB)

```

### 圖四：安全邊界、顯存熔斷與防護隔離圖 (graph LR)

```mermaid
graph LR
    subgraph Pointer_Fence["記憶體指針安全防線"]
        PF1["裸指針非空斷言: ptr.is_null() == false"]
        PF2["零堆內存分配: 循環內部 0 malloc"]
    end

    subgraph Numerical_Fence["數值計算容差邊界"]
        NF1["四元數模長誤差: norm_error <= 1e-6"]
        NF2["異常值拒絕率: NaN / Inf 100% 熔斷阻絕"]
    end

    subgraph Memory_Safety_Action["物理銷毀處置"]
        MA1["弱引用計數檢查: ref is None"]
        MA2["實測堆殘留: 0.000000 MB 嚴格清零"]
    end

    PF1 --> Memory_Safety_Action
    PF2 --> Memory_Safety_Action
    NF1 --> Memory_Safety_Action
    NF2 --> Memory_Safety_Action

```
---

### 表一：系統資源調配、臨界邊界與防禦矩陣表


| 階段別 (Phase) | 核心監測指標與合約變數 | 正常規格 (Nominal) | 臨界超標門檻 (Critical Limit) | 自動防禦處置動作 (Action) | Fallback 逃生路徑 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress**<br/>C-ABI 指針校驗 | **裸指針有效性**<br/>(`is_null_pointer`) | 非空合法地址 | **傳入空指針 (NULL / 0)**<br/>(記憶體違法) | C-ABI 邊界即刻阻絕調用，回傳錯誤狀態碼 `-1`。 | 終止當前 Task 並告警 |
| **Phase 2: Staging**<br/>浮點數值安全防護 | **異常值檢測 (NaN / Inf)**<br/>(`float_anomaly_detected`) | 實數浮點範圍 | **命中 NaN 或 Inf**<br/>(數值發散/溢位) | 內核立即中斷計算，回傳錯誤狀態碼 `-2`，拋棄當前計算批次。 | 保持原位並復用上一安全姿態 |
| **Phase 3: Compute**<br/>幾何算子計算誤差 | **四元數單位化模長誤差**<br/>(`quaternion_norm_error`) | <= 1e-6 (實測 1e-7) | **> 1e-5**<br/>(旋轉矩陣奇異) | 觸發 Gram-Schmidt 重構正規化，限制特徵梯度步長。 | 回退至單位四元數 [0,0,0,1] |
| **Phase 3: Compute**<br/>原生內核延遲 | **512 點雲原位投影耗時**<br/>(`simd_batch_latency_us`) | <= 500 us (實測 <100 us) | **> 800 us**<br/>(算子延遲超標) | 旁路切換為輕量純量流水線，啟動非阻塞計算排程。 | 降級為稀疏特徵採樣模式 |
| **Phase 4: Governance**<br/>ZDR 記憶體物理審計 | **堆記憶體殘留配額**<br/>(`zdr_residual_quota_mb`) | 0.000000 MB (0 殘留) | **> 0.000000 MB**<br/>(偵測到記憶體洩漏) | 強制執行原位清理與 `gc.collect()`，觸發 Memory Leak Panic。 | 終止進程並生成 Core Dump |