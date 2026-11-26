# TABLE 01 :: PG-MOD-61-AGENT-FULLSTACK-NEXUS Resource & Defense Matrix

| Phase | Core Module / Layer | Resource & Latency Spec | Anti-Pattern / Fault Mode | Hard Gate Standard | Damping & Recovery Strategy |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | LangGraph StateGraph & Token Router | Explicit `TypedDict` state, checkpointing, Local SLM `$0` priority | Infinite LLM loop or routing minor drift to slow 1Hz planner | `loop_count < 5` & Dual-Threshold `0.05 / 0.25` router | Route `0.05 < e <= 0.25` to 50Hz LoRA; trip `human_gate` at `loop >= 5` |
| **Phase 2: Staging** | MCP 2026-07-28 Host & Stdio Server | JSON-RPC 2.0 (`_meta` + `server/discover`), `< 5 ms` roundtrip | Cross-server history leak, deprecated `sampling`/`roots`, `>85Nm` | 1-to-1 isolation; `-32001` on `>85.0 Nm`; `-32002` on deprecated calls | Reject illegal tool payload & engage `1.35x` rigid damping |
| **Phase 3: Compute** | 3-Tier Dual-Brain & Rust Reflex Kernel | System 2 (`1-5Hz <300ms`), System 1 (`10-50Hz <20ms`), Spinal (`1000Hz <=1.85us`) | System 2 timeout blocking control, VRAM OOM collision, thermal drift | Spinal reflex `<= 1.85 us`; VRAM `< 48GB` warn / `< 50GB` E-STOP | Bypass timed-out System 2; heal `e(t) > 0.05` in `<=2MB` SRAM LoRA |
| **Phase 4: Governance** | Pre-ZDR Vault & 2-Pass ZDR WORM Guard | Pre-ZDR distillation + `0xAA -> 0x00` 2-Pass overwrite + SHA-256 WORM | Sensitive weights/telemetry left in RAM or wisdom lost on wipe | Residual memory `= 0.00 MB` & valid `WORM-MOD61` receipt | Stage sanitized LoRA vector into vault then execute 2-Pass zeroing |
