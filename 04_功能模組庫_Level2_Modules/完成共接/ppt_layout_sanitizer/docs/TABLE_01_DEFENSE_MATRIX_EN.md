# Table 01: PG-MOD-53 Full-Phase Resource Allocation & Defense Matrix (Pure ASCII)

| Phase | Node Name | Core Algorithm & Action | Critical Risk Boundary | Hard Gate Acceptance Criteria (Pass Gate) |
| :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | Placeholder & Ghost Audit | Parse `.pptx` OpenXML; inspect `<p:ph>`, empty ghost shells, `normAutofit`/`spAutoFit`, and font violations | Invalid path, corrupt ZIP/XML, NaN/negative telemetry | Fail-closed abort on invalid file; emit complete pre-audit counts |
| **Phase 2: Staging** | Blank Layout Lock & Snapshot | Freeze SHA-256 read-only backup, resolve 0-content-placeholder Blank Layout, check VRAM headroom | VRAM `>= 50.0 GB` or missing Blank Layout | VRAM `< 50.0 GB`; source SHA-256 recorded |
| **Phase 3: Compute** | Zero-Drift TextBox Rebuild | Purge all `<p:ph>` & ghost frames; rebuild non-empty text as independent TextBoxes (`MSO_AUTO_SIZE.NONE`); rebind Blank Layout | Legacy text drift, box collisions, undersized fonts | Title `>= 40pt`, Body `>= 18pt`, 80% Title Safe, `1.35x` rigid overlap damping |
| **Phase 4: Governance** | Post-Audit & 3-Pass ZDR | Re-audit output `.pptx` for zero residual placeholders/autofit; 3-Pass (`0xAA->0x55->0x00`) scratch wipe & WORM receipt | Scratch residual `> 0 B` or unpurged placeholder | `placeholders == 0`, `autofit == 0`, ZDR residual `0.00 MB`, WORM SHA-256 signed |
