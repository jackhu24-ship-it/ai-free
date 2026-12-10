# PG-MOD-53 (EP09): Bone-Skin Decoupled Unlimited Palette Vault & Linear Parallax Cover Spec

- **Module ID**: `PG-MOD-53-PPT-LAYOUT-SANITIZER` (EP09 Extension, Zero-Twin Convergence per Rule 122)
- **Canonical Spec Alias**: `SPEC-LEARN-PPT-PHANTOM-GRID` (`ppt_phantom_grid_mask_engine`)
- **Version**: `v11.2.0-EP09-UNLIMITED-VAULT`
- **Compliance**: Rule 65 (1920x1080 16:9 PNG), 80% Title Safe, WCAG 2.2 >= 4.5:1, 3-Pass ZDR (0.00 MB)

## 1. Architecture Overview (Three-Layer Bone-Skin Decoupled Drive)

1. **Layer 1 - External Unlimited Palette Vault (`config/palette_vault.yaml`)**:
   - Decouples all color palettes, typography serif flags, and cutout geometries from Python code.
   - Ships with 12 full-spectrum industrial/AI/automotive/editorial/biotech presets; hot-extensible without code edits.
2. **Layer 2 - Multi-Keyword Semantic Scoring Router (`resolve_palette`)**:
   - Scores topic strings against external vault keywords to select the optimal domain palette and cutout geometry.
3. **Layer 3 - Procedural HSL Harmony Synthesizer (`synthesize_procedural_palette`)**:
   - For novel unseen domains, deterministically derives an 85/10/5 WCAG >= 4.5:1 palette and cutout geometry from SHA-256 hash seed.

## 2. Four Dynamic Cutout Geometries & OpenXML Motion

- `diagonal_capsules`: 45-deg rotated staggered rounded-rectangle capsule array.
- `vertical_louvers`: Staggered vertical rounded-pill louvers.
- `staggered_squares`: 45-deg rotated staggered rounded-square matrix.
- `concentric_arcs`: Multi-ring concentric arc lens cutouts.
- **Hard Left-42% Shield**: Zero cutout leakage into the left 40% typography zone (`x >= 192px`, 80% Title Safe).
- **Linear Parallax `.pptx` Motion**: Real OpenXML `<p:animMotion path="M 0 0 L -0.1600 0" dur="4000" accel="0" decel="0" nodeType="withEffect"/>` on 120%-wide backdrop.

## 3. Defense Matrix (Table 1)

| Phase | Node | Invariant / Pass Gate |
| :--- | :--- | :--- |
| Phase 1: Ingress | `resolve_palette` | External YAML load + WCAG >= 4.5:1 contrast guarantee |
| Phase 2: Staging | `build_dynamic_cutout_mask` | `border_width == 0`, left-42% clean shield, 4 dynamic geometries |
| Phase 3: Compute | `inject_linear_motion_path` | `smooth_start == 0.0`, `smooth_end == 0.0`, `dur == 4000ms`, `bg_width >= 1.2x` |
| Phase 4: Governance | `render_cover` / `audit_presentation` | 1920x1080 PNG (> 10KB), 0 placeholders, 0 autofit traps, 4 Master Safe Guides |
