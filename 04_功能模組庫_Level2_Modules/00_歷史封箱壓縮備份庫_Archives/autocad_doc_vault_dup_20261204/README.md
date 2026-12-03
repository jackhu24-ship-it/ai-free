# PG-MOD-36-AUTOCAD-DOC-VAULT (autocad_doc_vault)

AutoCAD (.dxf/.dwg) and document template database freezer, extractor, and automated drawing/BOM/report synthesizer.
- Phase 1: Read-only timestamped snapshot freeze (`vault_ssot/golden_samples/`)
- Phase 2: `ezdxf` block, layer, attribute, and wire-length extraction into SQLite WAL + JSON + standalone block skeletons
- Phase 3: Database-driven `.dxf` + `.xlsx` BOM + `.html` report generation with 1.35x collision damping
- Phase 4: 2-Pass ZDR scratch wipe (`0xAA -> 0x00`, 0 bytes residual) + SHA-256 WORM receipt
