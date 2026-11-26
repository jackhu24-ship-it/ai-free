# SPEC-39: PG-MOD-39-STATE-QUEUE-DAEMON Architecture Specification
> **Module ID**: `PG-MOD-39-STATE-QUEUE-DAEMON` (SS-Tier Sovereign Edition)  
> **Evolution Axis**: Step 1: 7-Inch Sovereign Touch HUD Anchoring -> Step 2: Birth of 92% Multi-AI Autonomy x 8% Sovereign Hard Gate  
> **Compliance**: Pure ASCII per Section 3.4.24 | Section 3.4.48 Sovereign HITL Boundary | LAW-ENG-09 Mirror Sandbox Isolation  
> **Local Sandbox**: `C:\Users\User\mirror_sandbox\state_queue_daemon\`  
> **SSOT Vault**: `G:\...\04_...\state_queue_daemon\`

---

## 1. Executive Summary & Sovereign Architecture Principle

`PG-MOD-39-STATE-QUEUE-DAEMON` establishes the physical and cognitive backbone of the PHANToM Grid autonomous triad:

1. **7-Inch Sovereign Touch HUD Front-End (`:9091/hud`)**: Anchors human-machine command ergonomics first (`55%/45%` split grid, `H1 22px`, `Body 16px`, `54px` touch buttons, zero URL bar frameless kiosk mode) coupled to the Rust 50GB VRAM Guard (`:9090` 20Hz SSE stream).
2. **92% Autonomous Multi-AI Swarm (`ZeroCostCascadeRouter` + `AutonomousRelayDaemon`)**: Routes `90%+` of nominal engineering workloads to Tier 1 (`$0` Free Cloud SSOT + Rust + Ollama) with `0.2s` background relay across 26 specialized agents over SQLite WAL.
3. **8% Sovereign HITL Hard Gate (`SEC-3.4.48`)**: Locks any low-confidence (`< 0.95`), high-risk (`AGENTS.md` / SSOT constitution), or circuit-broken (`loop_count >= 5`) decision on the 7-inch HUD until explicit Commander `[Approve]` or `[Reject]` touch confirmation.
4. **Pre-ZDR Sanitized Skill Distillation & 2-Pass Wipe**: Extracts PII-free fault-to-damping signatures into `distilled_skills` prior to executing `0xAA -> 0x00` 2-Pass physical memory zeroization (`0.00 MB` residual) and WORM cryptographic receipt sealing.

---

## 2. Diagram 01: System Topology (`diagrams/01_system_topology.mmd`)

```mermaid
graph TD
    subgraph STAGE_A [Step 1: 7-Inch Sovereign Touch HUD Front-End]
        HUD7["7-Inch Touch HUD (:9091/hud)<br/>55% Control / 45% Telemetry | 54px Buttons"]
        RustGuard["Rust 50GB VRAM Guard (:9090)<br/>60 FPS Canvas & 20Hz SSE Stream"]
        RustGuard -->|Zero-Copy NVML Stream| HUD7
    end

    subgraph STAGE_B [Step 2: Birth of 92% Multi-AI Autonomy & 8% Sovereign Gate]
        HUD7 -->|Touch Ignite / Webhook :9091| CascadeRouter{"Zero-Cost Cascade Router<br/>(Tier 1 Free/Local First)"}
        CascadeRouter -->|90%+ Nominal Tasks ($0)| LocalTriBrain["Tier 1: Free Cloud SSOT + Rust + Ollama"]
        CascadeRouter -->|Retry >= 2 / VRAM >= 48GB / >4096 Tok| PaidCloud["Tier 3: Paid Cloud Gemini Escalation"]

        LocalTriBrain --> PreZDR["Pre-ZDR Skill Distiller & State Bus (SQLite WAL)"]
        PaidCloud --> PreZDR
        PreZDR -->|2-Pass Wipe 0xAA->0x00| RelayDaemon["0.2s Autonomous Relay Daemon (26 Agents)"]

        RelayDaemon --> Gate8{"8% Sovereign HITL Gate<br/>(Conf < 0.95 / Loop >= 5 / SSOT)"}
        Gate8 -->|Conf >= 0.95 & Safe| AutoSeal["Auto-Seal WORM & Sync G:\\ handoff.md"]
        Gate8 -->|Triggered Redline| HUD7
    end
```

---

## 3. Diagram 02: Lifecycle Sequence (`diagrams/02_lifecycle_sequence.mmd`)

```mermaid
sequenceDiagram
    autonumber
    participant Op as Sovereign Commander (7-Inch HUD)
    participant HUD as 7-Inch HUD Server (:9091/hud)
    participant Router as ZeroCostCascadeRouter
    participant Local as Tier 1: Rust + Ollama + Free SSOT
    participant Cloud as Tier 3: Paid Cloud Gemini API
    participant ZDR as Pre-ZDR Distiller & WORM Vault

    Op->>HUD: 1. Tap [Ignite Task] on 7-Inch Touch Panel (54px Button)
    HUD->>Router: 2. Evaluate Tokens, Complexity, VRAM & Retry Count
    alt Nominal Envelope (Tokens <= 4096 & VRAM < 48GB)
        Router->>Local: 3a. Dispatch to Tier 1 ($0 Cost Free/Local Engine)
        Local-->>ZDR: 4a. Return Telemetry Snapshot + Fault Signature
    else Local Exhausted (Retries >= 2) or Envelope Exceeded
        Router->>Cloud: 3b. Escalate to Tier 3 Paid Cloud Second-Opinion
        Cloud-->>ZDR: 4b. Return High-Reasoning Verdict + Confidence Score
    end
    ZDR->>ZDR: 5. Distill Sanitized Skill -> Wipe RAM (0xAA -> 0x00, 0.00MB)
    alt Confidence >= 0.95 & Loop < 5
        ZDR-->>HUD: 6a. Auto-Commit WORM Receipt to G:\ handoff.md & Update HUD
    else Confidence < 0.95 (8% Sovereign Hard Gate)
        ZDR-->>HUD: 6b. Lock Amber Alert on 7-Inch HUD -> Commander Tap [Approve/Reject]
    end
```

---

## 4. Diagram 03: Dynamic State & Damping Machine (`diagrams/03_state_transition.mmd`)

```mermaid
stateDiagram-v2
    [*] --> HUD_STANDBY : Boot Tri-Brain & Open 7-Inch Frameless App Window
    HUD_STANDBY --> TIER1_EXECUTION : Touch Ignite / External Webhook Event

    state TIER1_EXECUTION {
        [*] --> Rust_Ollama_Compute
        Rust_Ollama_Compute --> Local_Retry : Gate Failed (Retry 1 of 2)
        Local_Retry --> Rust_Ollama_Compute : Self-Healed Locally ($0)
        Rust_Ollama_Compute --> Damping_Engaged : Current > 180A / Torque > 85Nm / VRAM >= 48GB
        Damping_Engaged --> Rust_Ollama_Compute : Apply 1.35x Rigid Damping (< 1.85us)
    }

    TIER1_EXECUTION --> TIER3_PAID_ESCALATION : Retries >= 2 or Complexity >= 0.80
    TIER1_EXECUTION --> PRE_ZDR_DISTILL : Nominal Pass (Confidence >= 0.95)
    TIER3_PAID_ESCALATION --> PRE_ZDR_DISTILL : Cloud Audit Confidence >= 0.95
    TIER3_PAID_ESCALATION --> SOVEREIGN_HITL_LOCK : Confidence < 0.95 (8% Commander Gate)

    SOVEREIGN_HITL_LOCK --> PRE_ZDR_DISTILL : Commander Taps [Approve] on 7-Inch HUD
    SOVEREIGN_HITL_LOCK --> ZDR_EMERGENCY_PURGE : Commander Taps [Reject] or Loop >= 5

    PRE_ZDR_DISTILL --> ZDR_EMERGENCY_PURGE : Save Distilled Skill & Execute 0xAA->0x00
    ZDR_EMERGENCY_PURGE --> [*] : 0.00 MB Residual & WORM Receipt Displayed on HUD
```

---

## 5. Diagram 04: Safety Boundaries & Anti-Patterns (`diagrams/04_safety_boundaries.mmd`)

```mermaid
graph LR
    subgraph AntiPatterns [Forbidden Risk & UI Anti-Patterns]
        A1[Micro-fonts < 14px & cramped buttons on 7-inch screen]
        A2[Calling Paid Cloud API for routine $0 local tasks]
        A3[Unbounded multi-AI relay loops >= 5 or VRAM > 50GB]
        A4[AI self-merging AGENTS.md or leaving PII in RAM]
    end

    subgraph SovereignShield [PHANToM Grid Hard Boundaries]
        S1[compact_7inch: H1 22px, Body 16px, 55%/45% Split, 54px Touch Buttons]
        S2[ZeroCostCascadeRouter: Tier 1 Free/Local First, Paid Cloud Last Resort]
        S3[Loop >= 5 E-STOP + 48GB 1.35x Damping / 50GB OS SIGKILL]
        S4[SEC-3.4.48 8% HITL Gate + Pre-ZDR Wipe 0xAA->0x00 (0.00MB)]
    end

    A1 -.->|Typography & Touch Gate| S1
    A2 -.->|Cascade Cost Guard| S2
    A3 -.->|Circuit Breaker Watchdog| S3
    A4 -.->|Sovereign Constitution| S4
```

---

## 6. Table 01: Phase Resource & Defense Matrix

See [TABLE_01_DEFENSE_MATRIX.md](./TABLE_01_DEFENSE_MATRIX.md) for the complete 4-phase SLA, hard-gate, and recovery specification.

---

## 7. Verification & Acceptance Gates

- **Step 3 Atomic Closure (`tests/test_closure.py`)**: Validates latency (`<= 1.85us`), 50GB VRAM / 48GB warning boundary, `1.35x` rigid damping, and 2-Pass ZDR (`0.00 MB` residual).
- **Step 4 Two-Stage Black-Box Sandbox Stress (`tests/run_test_task.py`)**:
  - **Stage 1 (Gate A)**: 20 consecutive golden nominal cycles at `$0` Tier-1 cost with 20/20 autonomous daemon relays and `0.00 MB` ZDR residual.
  - **Stage 2 (Gate B)**: 4 chaos fault injections (210A overcurrent spinal E-STOP `<= 1.85us`, 48.8GB VRAM Tier-3 offload + Ollama eviction, `loop_count=5` circuit breaker, and Pre-ZDR PII-free skill distillation + 8% Sovereign HITL lock).
