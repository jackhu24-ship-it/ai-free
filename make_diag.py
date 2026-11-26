from pathlib import Path

MODULE_ROOT = Path(r"G:\我的雲端硬碟\260803_opencode\04_功能模組庫_Level2_Modules\mod_72_rapid_strike")
DIAG_DIR = MODULE_ROOT / "diagrams"
DIAG_DIR.mkdir(parents=True, exist_ok=True)

(DIAG_DIR / "01_system_topology.mmd").write_text("""graph TD
    A[Client / Hackathon Trigger] -->|Phase 1: Ingress & Gate| B(runner.py)
    B -->|Phase 2: Staging & Resources| C(strike_orchestrator.py)
    C -->|Phase 3: Core Strike Compute| D(golden_path_guard.py)
    D -->|Phase 4: Egress & Governance| E[Audit & ZDR Receipt Vault]""", encoding="utf-8")

(DIAG_DIR / "02_lifecycle_sequence.mmd").write_text("""sequenceDiagram
    autonumber
    participant C as Client
    participant R as Runner
    participant O as StrikeOrchestrator
    participant G as GoldenPathGuard
    C->>R: Initiate 72-Hour Rapid Strike Request
    R->>O: Validate Phase 1 Gates & Nonce
    O->>G: Allocate Staging & Check VRAM (< 50GB)
    G->>O: Execute Core Strike & Apply Damping (zeta >= 1.35)
    O->>R: Finalize Egress & Run ZDR Audit
    R->>C: Return Cryptographic Receipt & Status OK""", encoding="utf-8")

(DIAG_DIR / "03_state_transition.mmd").write_text("""stateDiagram-v2
    [*] --> Idle
    Idle --> IngressValidated : Phase 1: Pass
    IngressValidated --> StagingAllocated : Phase 2: VRAM < 50GB
    StagingAllocated --> StrikeComputing : Phase 3: Damping zeta >= 1.35
    StrikeComputing --> GovernanceComplete : Phase 4: ZDR Verified
    GovernanceComplete --> [*]
    StrikeComputing --> FaultFallback : VRAM >= 50GB or Timeout
    FaultFallback --> [*]""", encoding="utf-8")

(DIAG_DIR / "04_safety_boundaries.mmd").write_text("""graph LR
    subgraph Safety Perimeter
        direction TB
        V[VRAM Monitor: Limit 50GB] -->|Exceeded| F[Emergency Slab Reset]
        T[Timing Monitor: 72h Window] -->|Drift > Delta| D[Rigidity Damping 1.35x]
    end""", encoding="utf-8")

(DIAG_DIR / "05_defense_matrix.mmd").write_text("""graph TD
    DataIn[Raw Telemetry] --> Filter[Phase 1 Gate]
    Filter --> Buffer[Phase 2 Staging Slab]
    Buffer --> Guard[Phase 3 Damping Kernel]
    Guard --> Audit[Phase 4 ZDR Auditor]
    Audit --> Store[(Audit Receipts Vault)]""", encoding="utf-8")

print("[SUCCESS] 5 大 Mermaid 圖檔已成功落盤！")
