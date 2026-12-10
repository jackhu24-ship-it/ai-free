# PHANToM GRID :: SPEC_61_AGENT_FULLSTACK_NEXUS Architecture Whitepaper

## 1. System Identification & Rule 202 Upgrade Summary
- **Module ID**: `PG-MOD-61-AGENT-FULLSTACK-NEXUS` (`agent_fullstack_nexus`)
- **Governance**: 100% Pure ASCII | `<= 1.85 us` Spinal Reflex | 48GB Warning / 50GB VRAM E-STOP | `<= 85.0 Nm` Torque Gate | Pre-ZDR Cognitive Staging + 2-Pass ZDR `0.00 MB`

## 2. Four-Layer Full-Stack Architecture
### 2.1 Layer 1: Decision Orchestration (`src/orchestrator/`)
- **`langgraph_state_machine.py`**: Implements explicit `AgentWorkflowState` and Xiaomi's upgraded **Dual-Threshold `vigil_router`**:
  - `loop_count >= 5` -> `human_gate` (Circuit Breaker E-STOP).
  - `0.05 < residual_error <= 0.25` -> `physics_lora_healer` (50Hz SRAM self-healing without waking the slow 1Hz planner).
  - `residual_error > 0.25` -> `planner` (Macro replan with `1.35x` damping).
  - `requires_human_approval == True` -> `human_gate` (`interrupt_before`).
- **`token_brain_router.py`**: Prioritizes local SLM/Rust (`$0` token cost, `> 70%` savings), unloads idle models via `keep_alive=0`, engages `1.35x` damping at `48.0 GB` VRAM, and trips hard E-STOP at `50.0 GB`.

### 2.2 Layer 2: MCP 2026-07-28 Neural Connection (`src/mcp_bridge/`)
- **`mcp_host_arbiter.py`**: Enforces 1-to-1 client-server isolation (servers never see full chat history or peer server state) and `_meta` capability negotiation.
- **`local_hardware_server.py`**: Zero-latency stdio JSON-RPC 2.0 server supporting `initialize`, `server/discover`, `resources/read` (`telemetry://motor/status`), and `tools/call` (`set_target_torque` clamped at `|torque_nm| <= 85.0 Nm`, returning `-32001` on violation and `-32002` on deprecated `sampling`/`roots`).

### 2.3 Layer 3 & 4: GC-Free Rust Kernels & Pre-ZDR WORM Governance (`src/kernels/`)
- **`lib.rs`**: 500-1000Hz FOC/WBC control loop with `<= 1.85 us` spinal comparator reflex that cuts PWM and applies `1.35x` damping on over-torque/over-current.
- **`physics_lora_sram.rs`**: Static SRAM (`<= 2.0 MB`, zero heap allocation) `Physics-LoRA (r=4, alpha=8)` online residual compensator converging to `Loss < 0.05`.
- **`zdr_worm_guard.rs`**: Pre-ZDR sanitized skill staging followed by 2-Pass (`0xAA -> 0x00`) memory wipe with compiler fence and SHA-256 WORM receipt generation.
