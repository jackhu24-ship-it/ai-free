# PG-MOD-104-LOWVRAM-ANIME-PIPELINE :: Technical Specification (v1.0-SS)

> **Module ID**: `PG-MOD-104-LOWVRAM-ANIME-PIPELINE` (`mod_lowvram_anime_pipeline`)
> **Origin**: Distilled from *Low-Spec AI Lab* zero-cost 3-stage open-source anime short workflow (`ComfyUI -> Wan2.1/FramePack -> Kokoro + MoneyPrinterTurbo`)
> **Invariants**: `$0.00 USD` Paid Cloud | `<= 1.85 us` Kernel Ingress | `50.0 GB` VRAM Hard Fuse | `1.35x` Damping | `3-Pass ZDR (0.00 MB)` | `-14 LUFS` & `Title-Safe`

---

## 1. System Topology (`fig1_system_topology`)

```mermaid
flowchart LR
    SCRIPT["Script / Storyboard Prompt"] --> KERNEL["anime_pipeline_kernel.py<br/>(VRAM Fuse + 1.35x Damping + ZDR)"]
    KERNEL --> S1["Stage 1: ComfyUI Adapter<br/>(Seed & Style Lock)"]
    S1 --> S2["Stage 2: Wan2.1-Lite / FramePack<br/>(6-8GB VRAM / 8-16GB Mac)"]
    S2 --> S3["Stage 3: Kokoro TTS + MoneyPrinterTurbo<br/>(-14 LUFS + Title-Safe Subtitles)"]
    S3 --> OUT["Final MP4 + WORM Receipt (0.00 MB ZDR)"]
```

## 2. Temporal Sequence (`fig2_temporal_sequence`)

```mermaid
sequenceDiagram
    participant U as User / CLI
    participant K as Kernel Gate
    participant C as ComfyUI Lock
    participant V as Wan2.1 / FramePack
    participant A as Kokoro + MoneyPrinter
    U->>K: Submit script + HardwareProfile
    K->>K: Check VRAM (<50GB), CJK Gate, 1.35x Damping
    K->>C: Lock seed & style anchor
    C-->>V: Consistent keyframes
    V-->>A: Smooth 24/30/60fps clips
    A-->>K: Assembled MP4 (-14 LUFS)
    K->>K: 3-Pass ZDR scrub (0.00 MB) + WORM hash
    K-->>U: Return manifest + WORM receipt
```

## 3. Hardware Degradation State Machine (`fig3_state_machine`)

```mermaid
stateDiagram-v2
    [*] --> NORMAL_8GB: VRAM_LOAD < 0.70
    NORMAL_8GB --> DAMPED_135X: VRAM_LOAD >= 0.70 (1.35x Downshift)
    DAMPED_135X --> CPU_FALLBACK: Mac 8GB / Iris Xe
    DAMPED_135X --> E_STOP: VRAM >= 50.0 GB
    E_STOP --> ZDR_PURGE: 0xAA -> 0x55 -> 0x00
    ZDR_PURGE --> [*]
```

## 4. Defense Matrix (`fig4_defense_matrix` & Table 01)

```mermaid
flowchart TD
    G1["Gate 1: Zero Paid Cloud ($0.00)"] --> PASS["RELEASE_SEAL"]
    G2["Gate 2: 50.0 GB VRAM E-STOP + 1.35x Damping"] --> PASS
    G3["Gate 3: Optional 0% CJK Leak Guard"] --> PASS
    G4["Gate 4: 3-Pass ZDR (0.00 MB) + WORM"] --> PASS
```

| Gate | Threshold | Action on Violation |
| :--- | :--- | :--- |
| Warm-Path Ingress | `<= 1.85 us` | Deterministic fast-path rejection |
| VRAM Hard Fuse | `< 50.0 GB` (or `>= 0.85` ratio) | Immediate `E-STOP` + ZDR purge |
| Thermal / Memory Damping | `load_ratio >= 0.70` | `1.35x` resolution/FPS downshift |
| International Export | `zero_cjk_mode = True` | Block CJK characters in subtitles/prompts |
| Zero-Day Residual | `3-Pass (0xAA->0x55->0x00)` | `0.00 MB` residual + SHA-256 WORM receipt |
