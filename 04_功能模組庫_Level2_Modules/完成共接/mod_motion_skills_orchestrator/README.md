# PG-MOD-96-MOTION-SKILLS-ORCHESTRATOR (`MOD_MOTION_SKILLS_ORCHESTRATOR_V1_SS`)

Distilled from *7 AI Animation Skills* (HyperFrames, GSAP, Pixel2Motion, Remotion, Manim, Three.js, Deliver-and-Verify) with **anti-blind-acceptance**:
- **Kept**: Deterministic frame-exact timeline & damped spring physics, staggered SVG/UI choreography, automated keyframe contact-sheet & bounding-box critic, and zero-overlap routing.
- **Rejected / Delegated**: No duplicate 3D WebGL2 engine (delegates to `PG-MOD-92-AGENT-3D-67JS`), no duplicate 4K billboard (delegates to `PG-MOD-31-DYNAMIC-DIAGRAM`), no non-deterministic `random()` in frame renderers, and no heavy Chromium/Node dependency required for core deterministic timeline math.

## Hard Gates
- Deterministic render gate: rejects `random` / `time.time` non-seeded expressions.
- Title-safe & overlap critic: enforces `110px..135px` safe margin and zero overlapping bounding boxes.
- 50.0 GB VRAM fuse, `1.35x` damping on frame-budget overload, Pre-ZDR Zero-PII distillation, 3-Pass DoD ZDR (`0.00 MB`).
