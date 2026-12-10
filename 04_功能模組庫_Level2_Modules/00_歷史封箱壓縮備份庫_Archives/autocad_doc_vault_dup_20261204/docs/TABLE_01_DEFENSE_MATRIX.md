# Table 1: Full-Phase Resource & Defense Matrix
| Phase | Component | Spec | Anti-Pattern | Hard Gate | Damping / Recovery |
|---|---|---|---|---|---|
| Phase 1 Ingress | Snapshot Freezer | Read-only + SHA-256 | Overwriting raw CAD | 100% read-only isolation | Sandbox copy before parse |
| Phase 2 Staging | cad_extractor.py (ezdxf) | Layers, Blocks, Attribs, WAL DB | Missing blocks/attribs | 100% extraction coverage | Unclassified blocks routed to review |
| Phase 3 Compute | doc_synthesizer.py | DXF + XLSX BOM + HTML | Label overlap / BOM mismatch | 0 collisions, 100% BOM match | 1.35x spacing damping |
| Phase 4 Governance | ZDR & WORM Guard | 2-Pass 0xAA->0x00 | Temp file residual | 0.00 MB residual | Physical overwrite + SHA-256 receipt |
