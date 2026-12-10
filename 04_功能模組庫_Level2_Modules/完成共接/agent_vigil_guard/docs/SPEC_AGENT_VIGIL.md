# SPEC :: Agent Behavioral Boundary & Anti-Loop Watchdog Specification

## 1. System Topology
```mermaid
graph TD
    subgraph IngressLayer [Phase 1 Ingress Sentinel]
        A[Agent Request] --> B[Safety Pre-check]
        B --> C[Memory Staging]
    end
    subgraph VigilEngine [Level 1 Vigil Engine]
        C --> D[Recursive Loop Detector]
        D --> E[Privilege Escalation Filter]
        E --> Watchdog[Watchdog Arbiter]
    end
    subgraph SRAMKernel [Level 2 1.85us Kernel]
        Watchdog --> F[Triton Microkernel]
        F --> G[Latency Watchdog]
    end
    subgraph DampingGovernor [Phase 3 Damping Governor]
        G --> H{Step Count > 32}
        H -- Nominal --> I[Nominal Damping 1.00x]
        H -- Violation --> J[Active Damping 1.35x]
        I --> K[Secure Execution]
        J --> K
    end
    subgraph PhysicalSafety [Phase 4 ASIL-D Vault]
        K --> L{VRAM >= 50GB}
        L -- Yes --> M[Hardware E-STOP]
        L -- No --> N[Audit Receipt Seal]
        N --> O[2-Pass ZDR Purge]
        O --> P[WORM Audit Vault]
    end
```

## 2. Sequence Diagram
```mermaid
sequenceDiagram
    autonumber
    actor CISO as Auditor
    participant Gateway as Sentinel
    participant Engine as Engine
    participant Kernel as Kernel
    participant Vault as Vault

    CISO->>Gateway: Deploy Guardrail Policy
    Gateway->>Engine: Stream Inference Payload
    Engine->>Kernel: Compute Fused Matrix (<=1.85us)
    Kernel-->>Engine: Budget Cleared
    Engine->>Vault: Monitor Step Counter & Loop
    Vault-->>CISO: Signed Security Receipt (WORM-PASS)
```

## 3. State Machine
```mermaid
stateDiagram-v2
    [*] --> Standby
    Standby --> Monitoring: Runtime Initialized
    Monitoring --> Throttle: Step > 32 or Loop Detected
    Throttle --> Terminated: Safe Stop
    Terminated --> [*]: WORM Sealed
```

## 4. Security Boundary
```mermaid
graph LR
    subgraph Nominal [Zone 0 Nominal]
        N1[VRAM < 45GB]
        N2[Latency <= 1.85us]
    end
    subgraph Throttle [Zone 1 Throttle]
        T1[VRAM 45-50GB]
        T2[Damping 1.35x]
    end
    subgraph Meltdown [Zone 2 Meltdown]
        M1[VRAM >= 50GB E-STOP]
        M2[2-Pass ZDR Purge]
    end
    Nominal --> Throttle
    Throttle --> Meltdown
```

## 5. Defense Matrix
# 表一：AI 智慧體防禦模組防禦矩陣表 (Defense Matrix :: Agent Vigil Guard)

| 關鍵安全指標 | 標稱標準 | 警報臨界點 | 硬熔斷紅線 | 防禦阻尼機制 | ASIL 等級 |
| :--- | :---: | :---: | :---: | :--- | :---: |
| **看門狗算子延遲** | <= 1.85 us | 2.50 us | > 5.00 us | 回退 CPU 向量化算子 | ASIL-D |
| **全域顯存佔用 (VRAM)** | <= 28.0 GB | 45.0 GB | >= 50.0 GB | E-STOP 硬熔斷抱閘鎖死 | ASIL-D |
| **遞迴推理步數** | <= 32 Steps | 48 Steps | > 64 Steps | 1.35x 剛性阻尼強制截斷 | ASIL-D |
| **記憶體殘留清理** | 0.000000 MB | > 0.0001 MB | 任何弱引用未置零 | 2-Pass (0xAA -> 0x00) 覆寫 | ASIL-D |

