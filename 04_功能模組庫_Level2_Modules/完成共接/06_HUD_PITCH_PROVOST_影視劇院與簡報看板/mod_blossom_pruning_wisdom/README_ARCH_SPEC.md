# mod_blossom_pruning_wisdom 頂層架構白皮書（四圖一表）

- **來源參考**：https://youtube.com/shorts/JeQTWBxG5nY?si=fz7TJrRjvasMlbil
- **模組層級**：PHANToM Grid Level 2 Standard (SS-Grade Universal Factory)
- **領域板塊**：`HUD_PITCH_PROVOST` (SKILL_AUTO_DOCK_SIX_DOMAINS)
- **顯存熔斷紅線**：`50.0 GB`
- **阻尼抽檢步階**：`33% / 66%` Ollama Vision Critic（`1.35x` 剛性阻尼）

## 圖一：系統總體拓撲圖 (`graph TD`)
```mermaid
graph TD
    A[Ingress: Pose & Particle Tensors] --> B[Phase 1: Contiguity & NaN/Inf Gate]
    B --> C[Phase 2: Static Staging Arena]
    C --> D[Phase 3: Rust PyO3 / NumPy 4D Compute]
    D --> E[Phase 4: 3-Pass ZDR & SHA-256 Audit]
    F[AdaptiveVRAMGuard 50.0GB] -.-> C
    F -.-> D
```

## 圖二：全生命週期時序圖 (`sequenceDiagram`)
```mermaid
sequenceDiagram
    autonumber
    participant Orch as PHANToM Orchestrator
    participant Integ as pipeline_integration
    participant Ollama as Local Ollama Vision (33%/66%)
    participant Kernel as module_kernel
    participant ZDR as zdr_audit
    Orch->>Integ: step_hook(pose, particles, step_ratio, frame_bytes)
    alt step_ratio == 0.33 or step_ratio == 0.66
        Integ->>Ollama: 抽檢關鍵幀並回傳安全箝制建議
    end
    Integ->>Kernel: Phase 1..3 (Damping 1.35x / PBR / Fluid)
    Kernel->>ZDR: Phase 4 (0xAA->0x55->0x00 ZDR + SHA-256)
    ZDR-->>Orch: 回傳審計指紋與 7 吋看板遙測
```

## 圖三：動態數值與阻尼狀態轉移圖 (`stateDiagram-v2`)
```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> INGRESS_VALIDATED: Finite & Shape Pass
    INGRESS_VALIDATED --> STAGING_LOCKED: Static Buffer Bound
    STAGING_LOCKED --> NOMINAL_COMPUTE: Vel <= 1.8
    NOMINAL_COMPUTE --> DAMPED_COMPUTE: 33%/66% OR Spike > 1.8 (1.35x)
    DAMPED_COMPUTE --> ZDR_PURGING: Converged
    NOMINAL_COMPUTE --> ZDR_PURGING: Frame Done
    STAGING_LOCKED --> VRAM_FUSE_TRIPPED: VRAM > 50.0GB
    ZDR_PURGING --> [*]: 3-Pass Zeroed + SHA-256
```

## 圖四：安全邊界與顯存熔斷隔離圖 (`graph LR`)
```mermaid
graph LR
    U[Untrusted Tensors] --> G1[NaN/Inf Gate]
    G1 --> G2[VRAM <= 50.0GB]
    G2 --> C[Rust Rayon / NumPy Sandbox]
    C --> Z[3-Pass ZDR 0xAA->0x55->0x00 & SHA-256]
```

## 表一：全階段防禦矩陣表
| 階段代號 | 核心職責 | 臨界邊界 | Fallback 防禦策略 |
| :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | 維度、連續性與有限性檢查 | 零 NaN/Inf | 立即拋出 ValueError 阻斷 |
| **Phase 2: Staging** | 靜態工作區預分配 | 顯存 <= 50.0 GB | 觸發 VRAMFuseTrippedError 硬熔斷 |
| **Phase 3: Compute** | 4D 阻尼、PBR/SSS、流體推進 | 角速度 <= 1.8 | 啟用 1.35x 阻尼與離線降級 |
| **Phase 4: Governance** | 3-Pass 物理清零與指紋稽核 | 殘留 0.00 MB / 萬幀增量 < 512 KB | 強制 gc.collect() 與 zeroize 覆核 |
