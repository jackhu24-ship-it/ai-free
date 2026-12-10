# SPEC :: PG-MOD-FACTORY Specification

## 1. System Topology
```mermaid
graph TD
    subgraph IngressLayer [Phase 1 Ingress Sentinel]
        A[Module Fabricator Request] --> B[Nonce & VRAM Pre-check]
        B --> C[Mirror Sandbox Allocation]
    end
    subgraph SandboxEngine [Level 1 Sandbox Isolation]
        C --> D[7-Drawer Topology Scaffold]
        D --> E[Spec-First Whitepaper Synthesis]
        E --> F[Dual-Code & Kernel Injection]
    end
    subgraph AtomicGates [Phase 3 Atomic Gate Verification]
        F --> G{4 Atomic Gates Passed?}
        G -- Yes --> H[Truth Transfer & Atomic Migration]
        G -- No --> I[Sandboxed Rollout & Abort]
    end
    subgraph MasterRepo [Phase 4 Master Repo Sealed]
        H --> J[G-Drive Master Repo Target]
        J --> K[2-Pass ZDR Purge & WORM Receipt]
    end
```

## 2. Sequence Diagram
```mermaid
sequenceDiagram
    autonumber
    actor Commander as Supreme Commander
    participant Sandbox as Mirror Sandbox (C:)
    participant Fabricator as Fabricator Engine
    participant Gate as Atomic Gate Governor
    participant Vault as Master Repo (G:)

    Commander->>Sandbox: Trigger Sovereign Module Fabrication
    Sandbox->>Fabricator: Scaffold 7 Drawers & 5 Root Files
    Fabricator->>Fabricator: Inject Dual-Track Code & Triton Kernel
    Fabricator->>Gate: Execute Step 3 Atomic Closure Tests
    alt Tests Passed (All Green)
        Gate->>Vault: Atomic Migration to G-Drive Master Repo
        Vault->>Vault: Seal WORM Audit Receipt & Clean Sandbox
        Vault-->>Commander: Fabrication Success & Production Ready
    else Test Failure
        Gate->>Sandbox: Abort & Rollback Sandbox
        Sandbox-->>Commander: Error Log & Isolation Safeguard
    end
```

## 3. State Machine
```mermaid
stateDiagram-v2
    [*] --> Standby
    Standby --> Sandboxed: LAW-ENG-09 Mirror Sandbox Initialized
    Sandboxed --> Scaffolding: Act 1 7-Drawers Anchored
    Scaffolding --> Synthesizing: Act 2 Specs & Whitepaper Written
    Synthesizing --> Testing: Act 3 Dual-Code & Atomic Gates Executed
    Testing --> Migrated: All Gates Passed -> Truth Transfer to G-Drive
    Migrated --> [*]: WORM Sealed & Production Ready
```

## 4. Security Boundary
```mermaid
graph LR
    subgraph Nominal [Zone 0 Sandbox Nominal]
        N1[VRAM < 45GB]
        N2[Latency <= 1.85us]
    end
    subgraph Throttle [Zone 1 Sandbox Throttle]
        T1[VRAM 45-50GB]
        T2[Damping 1.35x]
    end
    subgraph Meltdown [Zone 2 Hard E-STOP]
        M1[VRAM >= 50GB E-STOP]
        M2[2-Pass ZDR Purge]
    end
    Nominal --> Throttle
    Throttle --> Meltdown
```

## 5. Defense Matrix
# 表一：模組化自舉軍工廠資源調配、臨界邊界與防禦矩陣表 (Defense Matrix :: PG-MOD-FACTORY)

| 關鍵安全指標 | 標稱標準 | 警報臨界點 | 硬熔斷紅線 | 防禦阻尼機制 | ASIL 等級 |
| :--- | :---: | :---: | :---: | :--- | :---: |
| **自舉構建算子延遲** | <= 1.85 us | 2.50 us | > 5.00 us | 回退 CPU 向量化算子 | ASIL-D |
| **全域顯存佔用 (VRAM)** | <= 32.0 GB | 45.0 GB | >= 50.0 GB | E-STOP 硬熔斷抱閘鎖死 | ASIL-D |
| **沙盒隔離同步抖動率** | <= 0.15 | 0.25 | > 0.40 | 啟動 1.35x 剛性阻尼與沙盒隔離 | ASIL-D |
| **記憶體殘留清理 (ZDR)** | 0.000000 MB | > 0.0001 MB | 任何弱引用未置零 | 2-Pass (0xAA -> 0x00) 覆寫 | ASIL-D |

