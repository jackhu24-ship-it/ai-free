# TABLE 01 :: PG-MOD-60-HIL-TRIBRAIN-MCP-V2 Defense & Upgrade Matrix

| Gate ID | Upgraded Subsystem | Textbook Flaw Corrected | Deterministic Defense Action | Damping / Bound | Residual Memory |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **GATE-01** | Shadow SIL Time-Travel | Blind symbolic execution without pre-rollout | Snapshot state, run 50-step SIL pre-check & rollback if HIL residual `> 0.25` | `1.35x` Damping | `0.00 MB` (2-Pass ZDR) |
| **GATE-02** | Stateless SHM MCP 2.0 | Stateful session hang on bus jitter | Enforce stateless `_meta` + SHM transport across Resources/Tools/Prompts | `<= 1.85 us` | `0.00 MB` (2-Pass ZDR) |
| **GATE-03** | 3-Timescale Tri-Brain | VLM + Rust VRAM collision & 1Hz/1000Hz gap | Unload VLM (`keep_alive=0`) before Rust P0 & adapt 50Hz `Physics-LoRA <= 2MB` | `0` VRAM Clash | `0.00 MB` (2-Pass ZDR) |
| **GATE-04** | Symbolic Tool Watchdog | Direct raw voltage/torque register access | Reject raw register writes; clamp `move_to_waypoint` to `<=12m/s` & `<=85Nm` | `ASIL-D` Clamp | `0.00 MB` (2-Pass ZDR) |
| **GATE-05** | Pre-ZDR Cognitive Vault | Memory wipe loses hardware tuning wisdom | Distill PII-free HIL residual into `cognitive_memory_vault` then wipe `0xAA->0x00` | `$0` Local Tier | `0.00 MB` (2-Pass ZDR) |
