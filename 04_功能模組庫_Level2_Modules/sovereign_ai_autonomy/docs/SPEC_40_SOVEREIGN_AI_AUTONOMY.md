# SPEC-40: PG-MOD-40-SOVEREIGN-AI-AUTONOMY Architecture Specification
> **Module ID**: `PG-MOD-40-SOVEREIGN-AI-AUTONOMY`  
> **Mission**: Birth of Sovereign AI Autonomy -- 26-Agent Multi-AI Swarm (`92%` Full-Autonomy Self-Evolving Execution) x `8%` Solo Commander Sovereign Hard Gate  
> **Compliance**: Pure ASCII per Section 3.4.24 | Section 3.4.48 Sovereign HITL Boundary | LAW-ENG-09 Mirror Sandbox Isolation

---

## 1. Architectural Charter

`PG-MOD-40-SOVEREIGN-AI-AUTONOMY` codifies the operating constitution of a 26-agent engineering swarm under one Solo Sovereign Commander (`Jack Hu`):
- **92% Autonomous Zone**: Routine architecture, Rust kernel engineering, assembly, cross-audit, and Pre-ZDR sanitized skill distillation execute end-to-end with zero human touches and `$0` Paid Cloud spend under Tier 1 priority.
- **8% Sovereign Redline Zone**: Constitutional edits (`AGENTS.md`), external commercial contracts, low-confidence verdicts (`confidence < 0.95`), prompt-injection anomalies, and runaway loops (`loop_count >= 5`) are deterministically intercepted and locked for Commander sign-off.

---

## 2. Diagram 01: Autonomy Topology (`diagrams/01_autonomy_topology.mmd`)

```mermaid
graph TD
    Commander([Solo Sovereign Commander: Jack Hu]) -->|Goal / 8% Final Sign-off| Ingress[Phase 1: Intent & Anti-Injection Ingress]

    subgraph AUTONOMOUS_SWARM_92PCT [92% Full-Autonomy Multi-AI Swarm (26 Agents)]
        Ingress --> CascadeRouter{Zero-Cost Cascade Router}
        CascadeRouter -->|90%+ Routine Tasks ($0)| Tier1[Tier 1: Free Cloud SSOT + Rust + Ollama]
        CascadeRouter -->|Retries >= 2 / >4096 Tok| Tier3[Tier 3: Paid Cloud Gemini Escalation]

        Tier1 --> CrossAudit[Dual-Agent Cross-Audit & Self-Healing Loop]
        Tier3 --> CrossAudit
        CrossAudit --> SkillDistiller[Pre-ZDR Sanitized Skill Distiller]
    end

    SkillDistiller -->|2-Pass Wipe 0xAA->0x00| Gate8{8% Sovereign HITL Gate}
    Gate8 -->|Conf >= 0.95 & Safe| AutoCommit[Auto-Seal WORM & Sync G:\\ handoff.md]
    Gate8 -->|Conf < 0.95 / Loop >= 5 / Core Law| Commander
```

---

## 3. Diagram 02: Autonomy Lifecycle (`diagrams/02_autonomy_lifecycle.mmd`)

```mermaid
sequenceDiagram
    autonumber
    participant Event as Trigger / Task Ingress
    participant Router as Zero-Cost Cascade Router
    participant Office as 26-Agent Swarm (Office 1/2/3)
    participant Auditor as Cross-Verification Auditor
    participant Distiller as Pre-ZDR Skill Distiller
    participant Commander as Sovereign Commander (8% Gate)

    Event->>Router: 1. Submit Task Payload & Telemetry Envelope
    Router->>Office: 2. Route to Tier-1 ($0 Free SSOT + Rust + Ollama)
    Office->>Office: 3. Office-2 Spec -> Office-1 Rust Kernel -> Office-3 Assembly
    Office->>Auditor: 4. Submit Execution Proof & Deterministic Metadata
    Auditor->>Auditor: 5. Anti-Prompt-Injection & Confidence Check
    alt Autonomous Pass (Confidence >= 0.95 & Loop < 5)
        Auditor->>Distiller: 6a. Strip PII, Distill Skill & Wipe RAM (0xAA -> 0x00)
        Distiller-->>Event: 7a. Issue WORM Receipt & Auto-Sync SSOT (0 Human Touches)
    else Sovereign Redline Triggered (Confidence < 0.95 or Core Law Edit)
        Auditor->>Commander: 6b. Lock Task as HITL_APPROVAL_REQUIRED
        Commander-->>Distiller: 7b. Commander Final Sign-Off -> Seal WORM & Purge
    end
```

---

## 4. Diagram 03: Autonomy State Machine (`diagrams/03_autonomy_state_machine.mmd`)

```mermaid
stateDiagram-v2
    [*] --> AUTONOMOUS_IDLE : 26 Agents Armed & State Bus Polling
    AUTONOMOUS_IDLE --> TIER1_ZERO_COST_EXEC : Task Dispatched ($0 Free/Local Priority)

    state TIER1_ZERO_COST_EXEC {
        [*] --> Swarm_Relay
        Swarm_Relay --> Self_Healing_Retry : Gate Failed (Retry 1 of 2, Apply 1.35x Damping)
        Self_Healing_Retry --> Swarm_Relay : Locally Resolved ($0)
        Swarm_Relay --> Cross_Verification : All 4 Gates Passed
    }

    TIER1_ZERO_COST_EXEC --> TIER3_PAID_ESCALATION : Retries >= 2 or Envelope Exceeded
    TIER3_PAID_ESCALATION --> SOVEREIGN_HITL_LOCK : Confidence < 0.95 (8% Commander Gate)
    TIER1_ZERO_COST_EXEC --> PRE_ZDR_EVOLUTION : Confidence >= 0.95 (92% Autonomous Pass)
    TIER3_PAID_ESCALATION --> PRE_ZDR_EVOLUTION : Cloud Audit Confidence >= 0.95

    SOVEREIGN_HITL_LOCK --> PRE_ZDR_EVOLUTION : Commander Approves
    SOVEREIGN_HITL_LOCK --> CIRCUIT_BREAKER_ESTOP : Commander Rejects or Loop >= 5
    TIER1_ZERO_COST_EXEC --> CIRCUIT_BREAKER_ESTOP : Loop >= 5 or VRAM >= 50GB

    PRE_ZDR_EVOLUTION --> ZDR_PURGED : Distill Skill & Overwrite RAM (0xAA -> 0x00)
    CIRCUIT_BREAKER_ESTOP --> ZDR_PURGED : Emergency Memory Wipe (0.00MB Residual)
    ZDR_PURGED --> [*]
```

---

## 5. Diagram 04: Sovereign Boundaries (`diagrams/04_sovereign_boundaries.mmd`)

```mermaid
graph LR
    Input[Task & Logs Stream] --> AntiInject{Deterministic Metadata Match?}
    AntiInject -->|Log Spoofing / Injection| BlockInject[Reject Fake Override & Flag Compromised]
    AntiInject -->|Verified| LoopGuard{Loop Count < 5 & VRAM < 50GB?}

    LoopGuard -->|Exceeded| HardEstop[Force ESTOP_LOOP_TRIPPED & SIGKILL]
    LoopGuard -->|Within Envelope| LawGuard{Modifies Core Law / External Contract?}

    LawGuard -->|Yes (8% Boundary)| LockHITL[Lock State: HITL_APPROVAL_REQUIRED]
    LawGuard -->|No (92% Autonomy)| ConfCheck{Confidence >= 0.95?}

    ConfCheck -->|No| LockHITL
    ConfCheck -->|Yes| DistillAndWipe[Pre-ZDR Skill Distill + 0xAA->0x00 Wipe + WORM]
```

---

## 6. Table 01: Autonomy & Defense Matrix

See [TABLE_01_AUTONOMY_MATRIX.md](./TABLE_01_AUTONOMY_MATRIX.md) for the complete 4-phase matrix.
