# SPEC :: Embodied World Model Specification

## 1. System Topology
```mermaid
graph TD
    subgraph IngressLayer [Phase 1 Ingress Sentinel]
        A[Embodied Action Request] --> B[Safety Pre-check]
        B --> C[Memory Staging]
    end
    subgraph EmbodiedEngine [Level 1 World Model Engine]
        C --> D[1024-Dim Latent Manifold Arbiter]
        D --> E[Cross-Embodiment Physics Simulator]
        E --> Watchdog[Triton Microsecond Watchdog]
    end
    subgraph SRAMKernel [Level 2 1.85us Kernel]
        Watchdog --> F[Triton Fused Embodied Microkernel]
        F --> G[Latency & Drift Watchdog]
    end
    subgraph DampingGovernor [Phase 3 Damping Governor]
        G --> H{Drift > 0.15 or Surge > 85%}
        H -- Nominal --> I[Nominal Damping 1.00x]
        H -- Violation --> J[Active Damping 1.35x & Self-Play Halt]
        I --> K[Embodied Execution Handshake]
        J --> K
    end
    subgraph PhysicalSafety [Phase 4 ASIL-D Vault]
        K --> L{VRAM >= 50GB}
        L -- Yes --> M[Hardware E-STOP & Brake Interlock]
        L -- No --> N[Audit Receipt Seal]
        N --> O[2-Pass ZDR Purge]
        O --> P[WORM Audit Vault]
    end
```

## 2. Sequence Diagram
```mermaid
sequenceDiagram
    autonumber
    actor CTO as Robotics CTO
    participant Gateway as Sentinel
    participant Engine as World Model Engine
    participant Kernel as Kernel
    participant Governor as Damping Governor
    participant Vault as Vault

    CTO->>Gateway: Initialize World Model Sandbox
    Gateway->>Engine: Stream Embodied Trajectory Payload
    Engine->>Kernel: Compute Fused Latent Manifold (<=1.85us)
    Kernel-->>Engine: Budget Cleared
    Engine->>Governor: Monitor Drift & Physics Invariant
    alt Physical Hallucination Drift > 0.15
        Governor->>Governor: Trip Active 1.35x Rigid Damping & Halt Self-Play
    else Nominal Latent Equilibrium
        Governor->>Governor: Maintain Nominal 1.00x Execution
    end
    Governor->>CTO: Real-time Spatiotemporal Prediction Seal
    CTO->>Vault: Session Complete & Clean Memory
    Vault->>Vault: 2-Pass Bitwise Overwrite (0xAA -> 0x00)
    Vault-->>CTO: Signed World Model Receipt (WORM-EMBODIED-PASS)
```

## 3. State Machine
```mermaid
stateDiagram-v2
    [*] --> Standby
    Standby --> Simulating: Trajectory Stream Ingress
    Simulating --> Intervened: Physical Drift > 0.15 Detected
    Intervened --> [*]: WORM Sealed & ZDR Purged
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
# 表一：物理世界具身智慧模組資源調配、臨界邊界與防禦矩陣表 (Defense Matrix :: Embodied World Model)

| 關鍵安全指標 | 標稱標準 | 警報臨界點 | 硬熔斷紅線 | 防禦阻尼機制 | ASIL 等級 |
| :--- | :---: | :---: | :---: | :--- | :---: |
| **隱空間算子延遲** | <= 1.85 us | 2.50 us | > 5.00 us | 回退 CPU 向量化算子 | ASIL-D |
| **全域顯存佔用 (VRAM)** | <= 32.0 GB | 45.0 GB | >= 50.0 GB | E-STOP 硬熔斷抱閘鎖死 | ASIL-D |
| **物理幻覺漂移率** | <= 0.15 | 0.25 | > 0.40 | 啟動 1.35x 剛性阻尼與自對弈暫停 | ASIL-D |
| **記憶體殘留清理 (ZDR)** | 0.000000 MB | > 0.0001 MB | 任何弱引用未置零 | 2-Pass (0xAA -> 0x00) 覆寫 | ASIL-D |

