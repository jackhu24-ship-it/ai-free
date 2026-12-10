# TABLE 01 :: PG-MOD-59-INDUSTRIAL-AGENT-CAD-HAL-NEXUS Defense Matrix

| Gate ID | Subsystem Pillar | Trigger / Fault Condition | Deterministic Defense Action | Damping / Limit | Residual Memory |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **GATE-01** | Tri-Framework Synthesizer | AutoGen Actor-Critic turns `> 3` or schema mismatch | Terminate debate at Turn 3 & enforce LangGraph fallback | `1.35x` Damping | `0.00 MB` (2-Pass ZDR) |
| **GATE-02** | MCP 2026 Industrial HAL | Deprecated `sampling`/`roots` or Torque `> 85.0 Nm` | Reject JSON-RPC `-32001` & clamp torque to `85.0 Nm` | `<= 85.0 Nm` | `0.00 MB` (2-Pass ZDR) |
| **GATE-03** | AutoCAD 9-Layer Assimilator | Model string or wire length mixed into `03_CONNECTORS` | Relocate model to `L9`, length to `L6` & assimilate ACI colors | `9-Layer` Orthogonal | `0.00 MB` (2-Pass ZDR) |
| **GATE-04** | L2 Harness Continuity Guard | Series fuse `JEF-709J` removed causing `CC > 1` | Retain inline series fuse in `02_HARNESS_GEOM` (`CC = 1`) | `100%` Connected | `0.00 MB` (2-Pass ZDR) |
| **GATE-05** | Pre-ZDR Cognitive Vault | Cycle completion or anomaly interception | Stage sanitized lesson into `cognitive_memory_vault` then wipe `0xAA->0x00` | `$0` Local Tier | `0.00 MB` (2-Pass ZDR) |
