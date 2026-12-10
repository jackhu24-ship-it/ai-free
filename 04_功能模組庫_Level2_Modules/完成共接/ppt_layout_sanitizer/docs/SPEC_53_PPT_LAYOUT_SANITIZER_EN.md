# PHANToM Grid :: PG-MOD-53-PPT-LAYOUT-SANITIZER Technical Specification (Pure ASCII)

- Module ID: `PG-MOD-53-PPT-LAYOUT-SANITIZER`
- Module Name: `ppt_layout_sanitizer`
- Sovereign Domain: `HUD_PITCH_PROVOST`
- Safety Tier: `ASIL-D 50GB VRAM Fuse | 1.35x Rigid Damping | 3-Pass ZDR (0.00MB)`
- Reference Lineage: `SPEC-LEARN-PPT01` (Blank Master Reset & Zero-Drift Independent TextBox Rebuild)

## 1. Core Engineering Invariants
1. **Placeholder & Ghost Frame Elimination**: All `<p:ph>` default placeholders and empty ghost placeholder shells are removed from slide XML.
2. **AutoFit Trap Removal**: `<a:normAutofit>` and `<a:spAutoFit>` are stripped and replaced with `MSO_AUTO_SIZE.NONE` so resizing boxes never mutates typography.
3. **Zero-Drift Blank Master Conversion**: Non-empty legacy placeholder text is extracted with exact bounding boxes, rebuilt as independent TextBoxes, clamped into the 80% Title Safe region, separated via `1.35x` rigid vertical damping on overlap, and rebound to the true Blank Slide Layout (`RT.SLIDE_LAYOUT`).
4. **Typography Floors**: Title font size `>= 40.0pt`, Body font size `>= 18.0pt`.
5. **Governance & ZDR**: ASIL-D `50.0 GB` VRAM hard fuse, 3-Pass DoD bitwise overwrite (`0xAA -> 0x55 -> 0x00`, `0.00 MB` residual), and WORM SHA-256 audit receipt.

## 2. Four Diagrams & One Matrix Index
- Diagram 01 (System Topology): `diagrams/01_system_topology.mmd`
- Diagram 02 (Lifecycle Sequence): `diagrams/02_lifecycle_sequence.mmd`
- Diagram 03 (State Transition): `diagrams/03_state_transition.mmd`
- Diagram 04 (Safety Boundaries): `diagrams/04_safety_boundaries.mmd`
- Table 01 (Defense Matrix): `docs/TABLE_01_DEFENSE_MATRIX_EN.md`
