# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Complete Self-Contained Act 2 Generator for 03_智能純電移動載具
Generates all 5 Mermaid vector diagrams, SPEC whitepaper, and BOM cost analysis.
"""
from pathlib import Path

BASE_DIR = Path(r"G:\我的雲端硬碟\260803_opencode\05_商業展示專區\03_智能純電移動載具")
DOCS_DIR = BASE_DIR / "docs"
DIAG_DIR = BASE_DIR / "diagrams"

DOCS_DIR.mkdir(parents=True, exist_ok=True)
DIAG_DIR.mkdir(parents=True, exist_ok=True)

# 1. 內建定義 5 大 Mermaid 向量圖資
d1 = """graph TD
    subgraph Ingress [Phase 1: Ingress and PBR Config]
        UI[Web Studio Client] --> NONCE[Nonce and VRAM Pre-check]
        NONCE --> PBR_CFG[Matte Carbon and Fluid Reflection Staging]
    end
    subgraph Compute [Phase 2 and 3: Microsecond Kernel and Vehicle Dynamics]
        PBR_CFG --> MACRO_KERN[Triton EV Propulsion Macro Kernel]
        MACRO_KERN --> EV_ENG[Cyber EV Chassis Geometry Engine]
        EV_ENG --> TRACK_ENG[4-Stage Tracking Orbit & Sub-bass Sound Shader]
    end
    subgraph Control [Interactive Inspection and Film Export]
        TRACK_ENG --> ORBIT[4-Stage Dynamic Dolly & 360 Orbit]
        ORBIT --> BOM_INSP[Live BOM Cost and Exploded View]
        BOM_INSP --> RECORDER[60 FPS Lossless MediaRecorder]
    end
    subgraph Safety [Phase 4: ASIL-D Meltdown and ZDR]
        RECORDER --> VRAM_WATCH[50GB VRAM Meltdown Watchdog]
        VRAM_WATCH --> PURGE[2-Pass ZDR Memory Purge]
        PURGE --> WORM_VAULT[WORM Audit Receipt Engine]
    end"""

d2 = """sequenceDiagram
    autonumber
    actor Customer as Enterprise Client / Investor
    participant Studio as Web Studio Frontend (3D Canvas)
    participant Kernel as Triton EV Propulsion Kernel
    participant Model as EV Chassis Geometry Engine
    participant Watchdog as ASIL-D VRAM Guard
    participant Vault as 2-Pass ZDR Vault

    Customer->>Studio: Open Cyber EV Studio
    Studio->>Watchdog: Check VRAM Budget (<50GB)
    Studio->>Kernel: Request Matte PBR & Sub-bass Audio (Latency <=1.85us)
    Kernel->>Model: Compute Carbon Monocoque & AWD Motors
    Model->>Studio: Render 60 FPS Photorealistic EV Supercar
    Customer->>Studio: Toggle 4-Stage Dolly Cinematic Track
    Customer->>Studio: Open BOM Cost Analysis & Exploded View
    Customer->>Studio: Export 60 FPS Lossless WebM Video
    Studio->>Vault: Trigger 2-Pass ZDR Purge
    Vault-->>Customer: Issue WORM Receipt"""

d3 = """stateDiagram-v2
    [*] --> Standby
    Standby --> DollyInspect: Select Cinematic Dolly
    DollyInspect --> OrbitRotation: Orbit Active
    OrbitRotation --> BomExploded: Exploded View
    BomExploded --> Standby: Reset View
    Standby --> HardMeltdown: VRAM Over 50GB
    HardMeltdown --> ZdrPurge: Immediate ESTOP
    Standby --> ZdrPurge: Video Export Done
    ZdrPurge --> [*]: ZDR Purge and WORM Receipt Signed"""

d4 = """graph LR
    subgraph Zone0 [Zone 0: Nominal Operating Zone]
        N1[VRAM: 0.0 - 45.0 GB]
        N2[Kernel Latency: <= 1.85 us]
        N3[Frame Budget: 60.0 FPS]
        N4[Damping Scalar: 1.00x]
    end
    subgraph Zone1 [Zone 1: Warning Throttle Zone]
        T1[VRAM: 45.0 - 50.0 GB]
        T2[Shader Overload Active]
        T3[Damping Jump: 1.35x Active]
    end
    subgraph Zone2 [Zone 2: ASIL-D Meltdown ESTOP]
        M1[VRAM: >= 50.0 GB]
        M2[FTTI Lock: <= 50.0 ms]
        M3[2-Pass ZDR Purge]
    end
    Zone0 --> Zone1
    Zone1 --> Zone2"""

d5 = """classDiagram
    class EVDiverseDefenseMatrix {
        +MacroKernelLatency : <= 1.85 us
        +GlobalVRAMMeltdown : 50.0 GB
        +FrameRateStability : 60.0 FPS
        +KinematicDamping : 1.35x
        +ZDRPurgePasses : 2-Pass
        +WORMReceiptProof : SHA256 Nonce
        +BOMCostAccuracy : 100%
    }"""

# 實體寫入 5 大 Mermaid 圖資
(DIAG_DIR / "01_system_topology.mmd").write_text(d1, encoding="utf-8")
(DIAG_DIR / "02_director_sequence.mmd").write_text(d2, encoding="utf-8")
(DIAG_DIR / "03_fsm_state_machine.mmd").write_text(d3, encoding="utf-8")
(DIAG_DIR / "04_security_boundary.mmd").write_text(d4, encoding="utf-8")
(DIAG_DIR / "05_defense_matrix_table.mmd").write_text(d5, encoding="utf-8")

# 2. 寫入完整的規格白皮書 SPEC_COMMERCIAL_EV.md
spec_content = f"""# SPEC :: 智慧純電移動載具商業級規格白皮書
> **產品型號** : PG-CYBER-EV-03 (PHANToM Cyber EV Concept Supercar)
> **所屬矩陣** : PHANToM GRID 商業展示專區 (05_商業展示專區)
> **最高統帥** : 🎬 霸丸總指揮官 Jack Hu (Solo Architect) ✕ 執行秘書：👩‍💼 小米

## 👑 一、系統架構與拓撲圖 (圖一)
```mermaid
{d1}