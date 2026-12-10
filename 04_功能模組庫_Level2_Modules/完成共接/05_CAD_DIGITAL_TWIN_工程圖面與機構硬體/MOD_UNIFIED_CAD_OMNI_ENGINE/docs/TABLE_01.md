# TABLE 01 - RESOURCE AND DEFENSE MATRIX

Module: MOD_UNIFIED_CAD_OMNI_ENGINE

Domain: CAD_DIGITAL_TWIN

| gate_id | gate_name | contract | enforced_in | observable_evidence | failure_type |
| --- | --- | --- | --- | --- | --- |
| G1 | Ingress schema | all required numeric fields present | omni_orchestrator ingress | typed exception before probe | SpecError |
| G2 | Numeric purity | bool and str rejected for every dimension | src/zdr_audit.guard_finite | typed exception | ValueError wrapped as SpecError |
| G3 | Finite guard | NaN and Inf rejected | src/zdr_audit.guard_finite | typed exception | ValueError wrapped as SpecError |
| G4 | Dimension envelope | 0.01 mm <= dimension <= 100000 mm | omni_orchestrator geometry check | typed exception | SpecError |
| G5 | Fillet positivity | fillet radius > 0 | omni_orchestrator geometry check | typed exception | SpecError |
| G6 | Polygon budget | faces <= 100000 | omni_orchestrator critic check | damping applied at 33 and 66 percent | informational |
| G7 | Track capability probe | status in REAL / UNAVAILABLE / ERROR | omni_orchestrator probe | report.tracks[*].status | informational |
| G8 | Strict routing | enabled track that is not REAL fails the run | omni_orchestrator routing | mode strict raises | BackendUnavailableError |
| G9 | DXF really written | file exists with byte count > 0 and DXF signature | adapters.open_cad_mcp_bridge | report.track_a.bytes on disk | DxfWriteError |
| G10 | GLB magic | first 4 bytes == 0x46546C67 | src/native_gltf_writer | report.track_c.magic | WriterError |
| G11 | GLB triangle count | indices length equals 3 x reported tris | native_gltf_writer | report.track_c.triangles | WriterError |
| G12 | Lattice minimum | rings >= 4 and segments >= 6 | native_gltf_writer.write_glb | typed exception | ValueError |
| G13 | VRAM fuse | declared usage < 50 GB | zdr_audit.VramProbe | report.vram.limit_gb | VramBreakerError |
| G14 | VRAM honesty | NVML absent implies measured false and used_gb null | zdr_audit.VramProbe | report.vram.measured | informational |
| G15 | ZDR wipe | 0xAA then 0x00 with byte scan residual 0 | zdr_audit.VramProbe / ZdrVault | report.zdr.residual_mb == 0.0 | ZdrError |
| G16 | Lifecycle order | INGRESS to PROBED to STAGED to COMPUTE to GOVERNANCE to IDLE | omni_orchestrator | report.transitions | OrchestratorError |

Rendered from 01_Specs/table1_resource_defense_matrix.csv
