# PHANToM GRID :: 頂層架構白皮書與規格書 (Spec Sheet)
## 模組二：Phantom_ZDR_Hardware_Shredder（裸金屬物理級記憶體銷毀與熔斷驅動）

---

### 一、頂層架構白皮書先行 ——「四圖一表」

#### 圖一：系統總體架構與拓撲圖 (graph TD)
```mermaid
graph TD
    Trigger["熔斷觸發源 (漂移超標 / 惡意重放 / 外部終止)"] -->|中斷訊號| IngressGate["Phase 1: Ingress 熔斷訊號裁決閘門"]
    IngressGate -->|鎖定實體記憶體範圍| LockPhase["Phase 2: Staging mlock 隔離與旁路快取阻斷"]
    
    subgraph Hardware_Shredder_Core["裸金屬硬體級銷毀引擎 (C-FFI / Assembly)"]
        LockPhase --> Pass1["Pass 1: 0x00 零值底層覆寫 (Zero Wipe)"]
        Pass1 --> Pass2["Pass 2: 0xFF 反相極化干擾 (Polarization Invert)"]
        Pass2 --> Pass3["Pass 3: 擬隨機噪聲二次覆蓋 (Entropy Wash)"]
        Pass3 --> CacheFlush["clflushopt / mfence (CPU Cache Line 物理驅逐)"]
    end
    
    CacheFlush --> Phase4Gov["Phase 4: Governance 弱引用核驗與零殘留審計"]
    Phase4Gov -->|審計指紋簽章| AuditStorage["S3 / 鏈上 ZDR 銷毀存證 JSON"]
    Phase4Gov -->|自癒復歸信號| FSM["FSM 降級自癒線程 (78.4ms 達標)"]
```

#### 圖二：全生命週期時序互動流向圖 (sequenceDiagram)
```mermaid
sequenceDiagram
    autonumber
    actor Sensor as 異常探針 (Chaos / Replay Detector)
    participant Ingress as 熔斷裁決閘門
    participant Staging as mlock 鎖定單元
    participant Shredder as C-FFI 硬體銷毀核心
    participant CPU as CPU Cache Line (L1/L2/L3)
    participant Governance as 治理與審計引擎

    Sensor->>Ingress: 發送 CRITICAL_PURGE 熔斷指令與指針位址
    Ingress->>Ingress: 驗證記憶體頁對齊邊界與長度範圍
    Ingress->>Staging: 呼叫 posix_mlock 禁止 Page Fault / Swap 換頁
    Staging->>Shredder: 注入記憶體控制代碼，接管未受管指針
    Shredder->>Shredder: 執行雙重穿透抹除 (0x00 ➔ 0xFF ➔ Pseudo-Entropy)
    Shredder->>CPU: 發出 clflush 指令，直接強制逐出快取至總線
    CPU-->>Shredder: 總線清空確認 (mfence 完成)
    Shredder->>Governance: 宣告實體銷毀完成 (回報耗時 Δt)
    Governance->>Governance: 執行零位元二次指紋抽檢 (Byte-level Assert)
    Governance->>Sensor: 發出 78.4ms 零痕跡安全自癒完成證明
```

#### 圖三：動態數值與阻尼狀態轉移圖 (stateDiagram-v2)
```mermaid
stateDiagram-v2
    [*] --> MEMORY_MONITORED: 緩存區分配並標記為 Ephemeral
    MEMORY_MONITORED --> LOCK_CONTAINMENT: 接收到 PURGE 脈衝信號
    
    LOCK_CONTAINMENT --> ZERO_WIPING: mlock 成功鎖定實體頁
    LOCK_CONTAINMENT --> EMERGENCY_FORCE: mlock 失敗 (權限受限)
    EMERGENCY_FORCE --> ZERO_WIPING: 啟用 Fallback 就地虛擬覆寫
    
    ZERO_WIPING --> INVERT_POLARITY: 0x00 覆寫完成
    INVERT_POLARITY --> CACHE_PURGE: 0xFF 反相覆寫完成
    CACHE_PURGE --> ZERO_AUDIT: clflush/mfence 快取物理驅逐完成
    
    ZERO_AUDIT --> PURGE_CONFIRMED: 抽樣校驗殘留位元 == 0
    ZERO_AUDIT --> TAMPER_ALERT: 檢測到殘留非零值 (防禦失敗)
    
    TAMPER_ALERT --> SYSTEM_HALT: 硬體級強制 Crash 防止外洩
    PURGE_CONFIRMED --> [*]: 釋放指針，狀態機回歸初始
```

#### 圖四：安全邊界、顯存熔斷與幾何防護隔離圖 (graph LR)
```mermaid
graph LR
    subgraph Thresholds["銷毀防禦臨界線"]
        T1["物理清空時間: T_purge ≤ 85.0 ms"]
        T2["實體位址鎖定: 禁止 Swap 分頁落盤"]
        T3["快取逐出範圍: 覆蓋全 L1/L2/L3 快取行"]
        T4["殘留位元率: 0.000000% 絕對純淨"]
    end
    
    subgraph Enforcement["物理級熔斷策略"]
        T1 -->|超標警戒| ForceAbort["強制切斷電源/進程終止"]
        T2 -->|防護動作| MLock["POSIX mlock 內存鎖定"]
        T3 -->|防護動作| CLFlush["ASM clflush 總線刷新"]
        T4 -->|防護動作| ZeroVerify["就地 0x00 比對與簽章生成"]
    end
```

#### 表一：系統資源調配、臨界邊界與防禦矩陣表
| 階段 (Phase) | 核心監控指標 | 正常規格 (Normal Spec) | 自動防護動作 (Auto Defense) | Fallback 逃生路徑 |
|---|---|---|---|---|
| **Phase 1: Ingress** | 指針合法性與長度邊界 | 頁對齊 (4096-byte aligned) | 拒絕越界請求並限制在合法區段 | 限制在局部保護性記憶體邊界 |
| **Phase 2: Staging** | 虛擬記憶體鎖定狀態 | `mlock(2) == 0`，禁止交換到硬碟 | 提升排程優先權並嘗試再次鎖定 | 略過 mlock 直接進行強制抹除 |
| **Phase 3: Compute** | 抹除總耗時與快取刷新 | 延遲 $\le 10.0\text{ ms}$，總自癒 $\le 85.0\text{ ms}$ | 啟動多執行緒並行向量化抹寫 | 切換至標準 Python/C 迴圈逐位寫零 |
| **Phase 4: Governance** | 抹除後殘留熵與審計雜湊 | 熵值 $= 0.000$，殘留字節全部 $0$ | 觸發二度破壞性覆蓋重寫 | 生成警報日誌並終止主行程 |

---

### 二、規格合約 (Specification Contract)
- **模組名稱**：`Phantom_ZDR_Hardware_Shredder`
- **所屬領域**：裸金屬實體記憶體銷毀與硬體級安全熔斷驅動 (ZDR Governance & Hardware Protection)
- **輸入合約 (Ingress Contract)**：
  - `target_buffer`: 指向實體記憶體或 ctypes 記憶體緩衝區 / bytearray / NumPy 陣列。
  - `length`: 緩衝區長度（位元組）。
  - `align_check`: 頁邊界對齊驗證（預設 4096-byte）。
- **硬體抹除演算法**：
  - **Pass 1**：`0x00` 全零底層物理覆寫 (Zero Wipe)。
  - **Pass 2**：`0xFF` 全壹反相極化干擾 (Polarization Invert)。
  - **Pass 3**：擬隨機熵值二次覆寫 (Pseudo-Entropy Wash) 或多輪清零覆寫。
  - **Cache Eviction**：`clflush` / `clflushopt` ＋ `mfence` 快取物理強制驅逐。
- **輸出合約 (Egress Contract)**：
  - `purged_bytes`: 實際銷毀的位元組數。
  - `elapsed_ms`: 實體銷毀耗時（毫秒，目標 $\le 10.0\text{ ms}$，全自癒 $\le 85.0\text{ ms}$）。
  - `zero_residual_rate`: 殘留位元率（嚴格 $0.000000\%$）。
  - `shred_hash`: 銷毀審計 SHA-256 數位指紋。
  - `status`: `PURGE_CONFIRMED`。
