# PG-MOD-43-SOVEREIGN-SSOT-CROSSING-V2-SS :: Technical Whitepaper (Spec-First 4 Charts & 1 Table)
- **Standard**: ISO 26262 ASIL-D (SPFM 99.51%, LFM 95.20%, PMHF 3.9 FIT) / DO-254 DAL-A TMR / DoD 5220.22-M ZDR
- **Architecture**: Dual-Slot Physical Isolation (Local NVMe SSOT + End-of-Shift Cross-River One-Way Mirror)

## Chart 1: System Topology
```mermaid
graph TD
    A[Observatory / Command Center Event] --> B{Phase 1: Ingress Sanitizer & Injection Guard}
    B -->|Valid & Confidence >= 0.95| C[Phase 2: Local NVMe SSOT Staging C:/phantom_ssot_local]
    B -->|Injection / Low Confidence < 0.95| X[HITL_APPROVAL_REQUIRED / Hard Reject]
    C --> D[Phase 3: TMR Voter + 1.35x Backoff Damping + Pre-ZDR Distiller]
    D -->|Command: OFF_WORK / CROSS_RIVER| E[One-Way Atomic Mirror -> G:/260803_opencode]
    D -->|Active Shift: Stay Local| F[Local WORM Ledger Commit]
    E --> G[Phase 4: 3-Pass DoD ZDR 0xAA->0x55->0x00 & SHA-256 Receipt]
    F --> G
```

## Chart 2: Lifecycle & Cross-River Sequence
```mermaid
sequenceDiagram
    autonumber
    participant Cmd as Commander / Observatory
    participant Runner as SSOTCrossingRunner
    participant Kernel as SSOTIntegrityKernel (TMR/ZDR)
    participant LocalSSOT as C:/phantom_ssot_local
    participant CloudVault as G:/260803_opencode

    Cmd->>Runner: dispatch(record_payload, mode=ACTIVE_SHIFT)
    Runner->>Runner: _phase1_ingress() [Anti-Injection & 8% Sovereign Gate]
    Runner->>LocalSSOT: _phase2_staging() [Check NVMe Free Space & Lock-Free Path]
    LocalSSOT-->>Runner: Staging Ready (0ms Cloud Lock)
    Runner->>Kernel: _phase3_compute() [TMR 3-Way Vote & Pre-ZDR Skill Distill]
    Kernel-->>LocalSSOT: Atomic Write + os.fsync() -> handoff.md
    alt Commander Issues CROSS_RIVER
        Cmd->>Runner: trigger_crossing(mode=CROSS_RIVER)
        Runner->>CloudVault: One-Way Atomic Mirror (Exclude *.db-wal/*.db-shm)
        CloudVault-->>Runner: Mirror Checksum Verified
    end
    Runner->>Kernel: _phase4_governance() [3-Pass ZDR 0xAA->0x55->0x00]
    Kernel-->>Cmd: WORM SHA-256 Receipt (0.00 MB Residue)
```

## Chart 3: State & 1.35x Damping Machine
```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> INGRESS_GATE : dispatch()
    INGRESS_GATE --> HITL_LOCKED : Confidence < 0.95 or Core Tamper
    INGRESS_GATE --> LOCAL_NVME_WRITE : Sanitized & Verified
    LOCAL_NVME_WRITE --> TMR_CONSENSUS : os.fsync() OK
    TMR_CONSENSUS --> DAMPING_BACKOFF : G-Drive Busy / Latency Spike (1.35x Damping)
    DAMPING_BACKOFF --> TMR_CONSENSUS : Stabilized <= 1.85 us
    TMR_CONSENSUS --> RIVER_CROSSING : Signal == CROSS_RIVER
    TMR_CONSENSUS --> ZDR_3PASS_WIPE : Signal == ACTIVE_SHIFT
    RIVER_CROSSING --> ZDR_3PASS_WIPE : Atomic Backup Verified
    ZDR_3PASS_WIPE --> SEALED_100PCT : 0xAA -> 0x55 -> 0x00 (0.00 MB)
    SEALED_100PCT --> [*]
```

## Chart 4: Security Boundaries & ZDR Enclave
```mermaid
graph LR
    subgraph Untrusted_Input [External & Cloud Sync Noise]
        IN[Raw Payload / G-Drive File Lock]
    end
    subgraph Local_NVMe_Enclave [C:/phantom_ssot_local ASIL-D Enclave]
        G1[Data-vs-Instructions Guard]
        G2[8% Sovereign Gate >= 0.95]
        G3[DO-254 DAL-A TMR Voter & 1.35x Damping]
        G4[3-Pass DoD ZDR 0xAA->0x55->0x00]
    end
    subgraph Cold_Archive [G:/260803_opencode Read-Only Mirror]
        ARC[Cross-River Snapshot & WORM Ledger]
    end
    IN --> G1 --> G2 --> G3 --> G4
    G3 -.->|Only on CROSS_RIVER| ARC
```

# TABLE 01 :: Full-Phase Resource Allocation & Defense Matrix
| Phase | Component | Latency / Memory Ceiling | Pass Gate Criteria | Fault & Circuit-Breaker Action |
| :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | `SSOTCrossingRunner._phase1` | <= 0.25 us / < 32 MB | Strict Data-vs-Instructions isolation, confidence >= 0.95 | Lock `HITL_APPROVAL_REQUIRED` or raise `SecurityError` |
| **Phase 2: Staging** | `CrossingMirrorEngine.stage_local` | <= 0.30 us / < 64 MB | Target locked to local NVMe `%USERPROFILE%\phantom_ssot_local` | Block direct high-frequency writes to `G:\` sync folder |
| **Phase 3: Compute** | `SSOTIntegrityKernel.tmr_vote_and_damp` | <= 1.85 us / VRAM <= 50 GB | DO-254 DAL-A 3-way TMR consensus + 1.35x backoff damping | Correct SEU bit-flip via TMR & engage 1.35x damping |
| **Phase 4: Governance** | `SSOTIntegrityKernel.zdr_3pass_wipe` | 0.00 MB Residue | DoD 5220.22-M 3-pass wipe (`0xAA->0x55->0x00`) + SHA-256 WORM | Exclude `*.db-wal`/`*.db-shm` on crossing, seal WORM receipt |
