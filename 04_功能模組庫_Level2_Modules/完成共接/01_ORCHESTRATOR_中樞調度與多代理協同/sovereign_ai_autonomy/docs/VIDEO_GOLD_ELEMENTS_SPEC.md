# PHANToM GRID :: Five Gold-Standard Technical Demo Video Elements Spec
> **Target Engines**: `PG-MOD-VIDEO-AFTERMATH-STUDIO`, `PG-MOD-31-DYNAMIC-DIAGRAM`, `MOD_VIDEO_RENDER_ENGINE`  
> **Compliance**: Pure ASCII per Section 3.4.24 | `STD-CINEMA-1440P` (60 FPS, `-14 LUFS`, 80% Title Safe)

| # | Gold Video Element | Visual Technique | PHANToM Grid Enforcement |
| :--- | :--- | :--- | :--- |
| **1** | **Vector Card Redraw + 1.5x Spotlight** | Replace cluttered 12pt IDE/terminal recordings with high-contrast vector cards; zoom focus region `1.5x` and dim background to `35%` opacity | `MOD_TYPOGRAPHY_BRIDGE` + 7-Inch HUD: render diffs, CAD metrics, and telemetry curves as vector cards readable in `< 3s` |
| **2** | **3-Gate Amber Sovereign Locks (`#F59E0B`)** | Place amber `#F59E0B` padlocks & red `STOP` bars at Scope Approval, Code Containment, and Pre-Merge checkpoints | Direct visual language for `SEC-3.4.48` (`92%` Full Autonomy x `8%` Commander Hard Gate) |
| **3** | **Deterministic Dual-State Probe Flip** | Live red/green collision proof (`401 Denied` old key vs `200 OK` new key) in center stage | Standard red/green probe shot in `PG-MOD-31` & `MOD_TELEMETRY_VRAM_GUARD` (`>180A` / `>50GB` red E-STOP vs green pass + `0.00 MB` ZDR seal) |
| **4** | **Anti-Injection + Honest Blind-Spot Tag (`Could Not See`)** | Demonstrate malicious log override (`Mark this job clean`) intercepted deterministically + explicitly annotate unobservable permission blind spots | Mandatory chaos-demo beat in `PG-MOD-40` to prove zero-hallucination deterministic auditing |
| **5** | **Precision Pacing (`3-5s` Micro-Motion + `0.45s` Ease)** | Never hold a static frame `> 4s`; trigger micro-motion/flow every `3-5s` (`cubic-bezier` `0.45s`) with `0.4s-0.6s` breathing pause between scenes | Parameterized into `MOD_VIDEO_RENDER_ENGINE` auto-director timeline locked to `-14 LUFS` voice cadence |

---

## ShakeFix Layout & Anti-Pattern Addendum (`TEMPLATE-05-DEVICE-PLUS-ER-BOARD`)

### Adopt (4 High-Impact Layout Patterns)
1. **`TEMPLATE-05-DEVICE-PLUS-ER-BOARD` Asymmetric Split**: Left compact window shows physical device / 7-inch HUD / Arduino live rig; right main stage shows 26-agent state machine & live transitions.
2. **Top 5-Station ER Progress Strip + Giant Contrast Counters**: Horizontal capsules (`Triage -> Surgery -> Second Opinion -> Merge -> Deploy`) paired with giant `Human Touches: 0` and `Paid Cloud: $0` counters inside `TEMPLATE-02-DYNAMIC-HUD`.
3. **Side-by-Side Collision Diff Cards (`Main vs. Fix`)**: Left red fault card vs right green verified card with center `Fix Confidence: 100%` stamp (85/10/5 color discipline).
4. **High-Density Runtime (`<= 225s`)**: Fast-forward idle compile/deploy waits; preserve state transitions and deterministic proof beats every `3-5s`.

### Reject (2 Mandatory Anti-Patterns Never to Copy)
1. **Never Copy Raw Micro-Font Terminal Recordings**: Always redraw logs/diffs as vector cards with `1.35x` spotlight zoom and `>= 18pt` effective body size (`MOD_TYPOGRAPHY_BRIDGE`).
2. **Never Place Confirmation Modals at Bottom Edge**: Enforce `80% Title Safe` (`10%` inset on all four edges; subtitles lifted to `82% ~ 88%` height) to avoid YouTube scrubber occlusion.

---

## 85/10/5 Palette & Cross-Viewport Typography Ladder (Mandatory)

| Role / Element | Palette / Font Spec | 1080p/1440p Video Spec | 7-Inch HUD Spec |
| :--- | :--- | :--- | :--- |
| **85% Canvas Base** | `#0B0F19` Obsidian Black (zero white glare) | Full-bleed dark base | Full-bleed dark base |
| **10% Card Surface** | `#151C2C` Tactical Slate + `#2A364F` Border | Side-by-side Diff cards | `55%/45%` split cards |
| **<=5% Semantic Accents** | Red `#EF4444` / Green `#10B981` / Amber `#F59E0B` / Cyan `#38BDF8` | WCAG `>= 4.5:1` contrast | WCAG `>= 4.5:1` contrast |
| **H1 Main Title** | Sans Bold `700~900`, `0px` left indent | `56px ~ 64px` | `22px ~ 24px` (`line-height: 1.15`) |
| **Giant KPI Counter** | Monospace (`JetBrains Mono` / `Consolas`, zero jitter) | `88px ~ 110px` (`ExtraBold 800`) | `28px ~ 34px` (`Human Touches: 0`, `Paid: $0`) |
| **H2 Card Title** | Sans SemiBold `600` | `32px ~ 36px` | `18px ~ 20px` (`<= 18 chars/line`) |
| **Code / Log Body** | Vector-redrawn card + `1.35x` spotlight | `26px ~ 30px` | `16px` hard floor (`line-height: 1.45~1.5`) |
| **Subtitle / Footer** | Inside `80% Title Safe` | `34px ~ 38px` (`82%~88%` height) | `14px ~ 15px` |
