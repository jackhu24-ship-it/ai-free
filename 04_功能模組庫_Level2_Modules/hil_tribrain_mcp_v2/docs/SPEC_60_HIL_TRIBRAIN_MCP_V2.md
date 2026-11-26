# PHANToM GRID :: SPEC_60_HIL_TRIBRAIN_MCP_V2 Architecture Whitepaper

## 1. Executive Summary & Rule 202 Critical Upgrade Rationale
- **Module ID**: `PG-MOD-60-HIL-TRIBRAIN-MCP-V2` (`hil_tribrain_mcp_v2`)
- **Commander Xiaomi's Critical Assessment**:
  1. **Why Stateful MCP Sessions Fail in HIL**: A 1-to-1 stateful session drops context during microsecond CAN-FD bus resets. We upgrade to **Stateless `_meta` JSON-RPC 2.0 + Zero-Copy SHM transport (`<= 1.85 us`)** while preserving the three canonical primitives (`Resources`, `Tools`, `Prompts`).
  2. **Why 2-Layer Dual-Brain Is Insufficient**: A 500ms-2s Slow Brain cannot adapt to sudden tire slip or actuator thermal drift, while a 1000Hz fixed PID lacks parameter plasticity. We insert a **50Hz `Physics-LoRA (r=4, alpha=8)` Mid-Tier** inside static SRAM (`<= 2MB`) and enforce **`keep_alive=0` VRAM mutual exclusion** between the VLM Slow Brain and Rust Fast Brain.
  3. **Why Symbolic Tool Boundaries Need Shadow SIL Time-Travel**: High-level symbolic calls (`move_to_waypoint(x, y, max_vel)`) are first checkpointed via LangGraph state snapshots and pre-tested in a 50-step AutoGen Shadow SIL simulation before actuating physical HIL buses (`SocketCAN / CAN-FD / EtherCAT / ROS 2 DDS`).

## 2. Core Subsystem Specifications
### 2.1 Pillar 1: Time-Travel Shadow SIL-to-HIL State Graph
- Snapshots hardware state before every symbolic tool invocation.
- Runs a 50-step Shadow SIL check; if physical HIL feedback diverges (`residual > 0.25`), executes a deterministic time-travel rollback to the safe checkpoint and engages `1.35x` damping.

### 2.2 Pillar 2: Stateless Zero-Copy SHM MCP 2.0 Bus
- Exposes `Resources` (app-controlled read-only sensor snapshots), `Tools` (model-invoked symbolic actuators with strict schema validation), and `Prompts` (user-triggered SOP templates) over stateless JSON-RPC 2.0.

### 2.3 Pillar 3: Three-Timescale Tri-Brain & Symbolic Hardware Watchdog
- Blocks raw voltage/torque register writes from the LLM; only symbolic `move_to_waypoint(x, y, max_vel)` calls are accepted, clamped to `max_vel <= 12.0 m/s` and `torque <= 85.0 Nm`.
