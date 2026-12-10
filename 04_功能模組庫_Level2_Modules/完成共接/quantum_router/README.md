# 🏛️ PHANToM GRID :: `MOD_QUANTUM_SWARM_ROUTER` (跨雲多智能體動態負載與決策路由引擎)

> **模組代號**：`MOD_QUANTUM_SWARM_ROUTER` (`mod_quantum_swarm_router` / `quantum_router`)  
> **核心指標**：跨雲多智能體負載均衡與容錯熔斷 (延遲 < 50ms / SRAM <= 1.85us)  
> **驗收標語**：`[ ALL 3 MODULES & 12 TASKS PASSED - PRODUCTION READY ]`

## 📂 七大黃金抽屜結構樹
- `docs/SPEC_QUANTUM_SWARM_ROUTER.md` : 四圖一表頂層架構白皮書
- `diagrams/01~05_*.mmd` : 純圓括號 Mermaid 圖紙庫
- `src/runner.py` : Track A `QuantumSwarmRouterRunner` 四步閉環執行器
- `src/kernels/quantum_router_sram_kernel.py` : Track B1 `QuantumRouterSRAMKernel` 微秒級 SRAM 算子 (`<= 1.85 us`)
- `src/engine/quantum_swarm_router_engine.py` : Track B2 `QuantumSwarmRouterEngine` 核心防禦與業務引擎
- `tests/test_closure.py` & `tests/run_test_task.py` : 四大門禁與 50/50 黑盒驗收
