# PG-MOD-53-PPT-LAYOUT-SANITIZER (`ppt_layout_sanitizer`)

Automated `.pptx` Blank-Master Layout Sanitizer & Zero-Drift Independent TextBox Rebuilder for PHANToM Grid (`Domain: HUD_PITCH_PROVOST`).

- Purges default placeholders (`<p:ph>`), ghost empty frames, and `normAutofit`/`spAutoFit` traps.
- Rebuilds legacy placeholder text into independent TextBoxes (`MSO_AUTO_SIZE.NONE`) bound to a true Blank Slide Layout.
- Enforces PHANToM Grid typography floors (Title `>= 40pt`, Body `>= 18pt`), 80% Title Safe clamping, and `1.35x` rigid overlap damping.
- Enforces ASIL-D `50.0 GB` VRAM fuse, 3-Pass ZDR (`0.00 MB` residual), and WORM SHA-256 audit receipts.
