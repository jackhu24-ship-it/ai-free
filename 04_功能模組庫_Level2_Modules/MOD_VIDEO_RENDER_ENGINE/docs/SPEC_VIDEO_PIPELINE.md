# SPEC_VIDEO_PIPELINE: PHANToM Grid STD-VIDEO v4.0 & Skeleton Palette Spec (v5.3.0)

## 1. System Architecture Diagram
```mermaid
flowchart LR
A[Contest Brief & Script Input] --> B[Stage 1: Ingress\nTheme DNA & Skeleton Palette Routing]
B --> C[Stage 2: Staging\nSTD-VIDEO v4.0 Geometry & Hex Binding]
C --> D[Stage 3: Compute\nRust 60Hz HUD & Compositor]
D --> E[Stage 4: Governance\nRedline Gate + 2-Pass ZDR Wipe]
E --> F[Deliverables\n2560x1440 2K Master MP4 + Cover]
```

## 2. Theme Injection & AV Sync Sequence Diagram
```mermaid
sequenceDiagram
participant Brief as ThemeDirector
participant Script as StoryboardEngine
participant TTS as AcousticTimelineAnalyzer
participant Render as DualTemplateRenderer
participant Gate as VisualGateVerifier

Brief->>Script: Inject Track Skeleton Palette & Template ID
Script->>TTS: Submit scene narration scripts
TTS-->>Script: Return VAD millisecond timestamps
Script->>Render: Bind Hex Palette Tokens & 55/45 Split
Render->>Render: Draw inner cards (inset >= 6px, 48px padding)
Render->>Render: Final Render Pass: Top-cap outer border (PITFALL-29)
Render->>Gate: Submit rendered frames for redline & contrast scan
Gate-->>Script: Pass (0 overflow, valid contrast) -> Export 1440P Master
```

## 3. Render Lifecycle State Machine Diagram
```mermaid
stateDiagram-v2
[*] --> IDLE
IDLE --> THEME_ROUTING: Parse Contest Track & Inject Skeleton Palette
THEME_ROUTING --> LAYOUT_CHECK: Verify 55/45 Split, Hex Contrast & Font Hierarchy
LAYOUT_CHECK --> RENDERING: Geometry & Safe-Zone Verified
LAYOUT_CHECK --> ERROR_REDLINE: Triggered PITFALL-29 / 30 / 38 or Invalid Hex
RENDERING --> VRAM_GUARD: Poll GPU Memory (ASIL-D)
VRAM_GUARD --> ZDR_PURGE: Render Complete (<= 50.0 GB)
VRAM_GUARD --> ABORT_MELTDOWN: VRAM > 50.0 GB Hard Cutoff
ZDR_PURGE --> [*]: 0xAA -> 0x00 Wipe & Issue Receipt
```

## 4. Dual-Column Skeleton Palette & Safe Boundary Diagram
```mermaid
flowchart TB
subgraph MasterCanvas ["2560x1440 2K QHD Full Viewport (Skeleton Palette Bound)"]
    subgraph MainSplit ["Upper Telemetry & Focus Zone"]
        LeftCol["Left Column (55%) :: 3-Tier Dynamic Focus Cards\nCanvas: #0B0F19 | Card Surface: #111827 | Active Border: #F59E0B (10px)\n[TAG] -> STEP X/3 (24px #00E5FF) | h1 (54px #FFFFFF) | h2 (28px #38BDF8)\n[ACTIVE] Card: 32px #F59E0B Title, 26px #FFFFFF Body, 48px Padding"]
        RightCol["Right Column (45%) :: Live System Telemetry HUD\nLIVE SYSTEM TELEMETRY (28px #00E5FF) + 60Hz Pulse (#10B981)\n800x48px Oscilloscope | 50.0GB Guard (#EF4444) | ZDR 0.000000 MB\n[VERIFIED] Emerald Stamp (#10B981)"]
    end
    BottomBar["Bottom Broadcast Subtitle Streamer Bar\nBorder: 2px solid #00F0FF | NARRATION Badge (28px) | Dynamic Captions (38px #FFFFFF)"]
end
```

## 5. Contest Track Skeleton Palettes & Quality Gate Matrix
| Contest Track | Skeleton Palette ID | Bound Template | Primary / Accent Hex Tokens | Narrative & Pacing Strategy |
| :--- | :--- | :--- | :--- | :--- |
| Algorithm / CLI / DevTools | SKIN_ALGO_CYAN | TEMPLATE-01-TERMINAL-LOGS | Base #0B0F19, Active #102037, Cyan #00E5FF, Tag #F97316 | Surgical code diff walkthrough; 42pt single-line subtitle lock |
| Spatial / Robotics / Telemetry | SKIN_SPATIAL_EMERALD | TEMPLATE-02-DYNAMIC-HUD | Base #0B0F19, Amber #F59E0B, Emerald #10B981, Streamer #00F0FF | 55/45 real-time HUD; 60Hz waveform & microsecond telemetry |
| Security / Chaos / Red-Blue | SKIN_SECURITY_CRIMSON | TEMPLATE-03-CHAOS-ARENA | Base #090D16, Crimson #EF4444, Shield Cyan #00F0FF, Amber #F59E0B | Fast 3-5s cuts; adversarial attack vs circuit-breaker impact |
| Governance / Keynote / ROI | SKIN_KEYNOTE_AMBER | TEMPLATE-04-STORY-CANVAS | Base #0B0F19, Surface #111827, Amber #F59E0B, Pure White #FFFFFF | Human impact hook -> 2.5s static pause on deterministic audit |

## 6. Defense & Visual Redline Matrix
| Risk Category | Rule ID | Trigger Condition (Redline) | Mandatory System Defense | Acceptance Gate |
| :--- | :--- | :--- | :--- | :--- |
| Palette Corruption | PALETTE-GATE | Invalid hex code or low contrast ratio | Validate all #RRGGBB tokens against assets/color_palette.json | 100% valid hex tokens |
| Border Occlusion | PITFALL-29 | Inner card background overwrites outer border | Inner containers inset >= 6px; outer border drawn in final render pass | 100% continuous outer border |
| Nested Box Clutter | PITFALL-30 | Multi-layer thin borders inside top banner | Remove inner cyan border on top banner; use clean floating layout | Max 1 outer frame per block |
| Typography Inversion | PITFALL-38 | Card title < body font size or text overflow | Active card title 32px > body 26px (48px padding); single-line subtitle enforcement | Zero text overflow; clear hierarchy |
| AV Desync & VRAM | ASIL-D-GATE | Subtitle desync or GPU VRAM > 50.0 GB | Frame-locked VAD timestamps (< +/- 50ms) + 50.0 GB hard meltdown cutoff | Sync verified & ZDR 0.000000 MB |
