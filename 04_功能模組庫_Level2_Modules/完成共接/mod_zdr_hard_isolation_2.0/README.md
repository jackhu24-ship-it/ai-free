# 🏛️ PHANToM GRID :: `MOD_ZDR_HARD_ISOLATION_2.0` (硬體級安全沙盒與零殘留物理銷毀閘道 2.0)

> **模組代號**：`MOD_ZDR_HARD_ISOLATION_2.0` (`mod_zdr_hard_isolation_2.0` / `zdr_v2`)  
> **核心指標**：記憶體加密暫存、2-Pass ZDR (0xAA->0x00) 3秒內無痕清空與 Git Audit 簽核  
> **驗收標語**：`[ ALL 3 MODULES & 12 TASKS PASSED - PRODUCTION READY ]`

## 📂 七大黃金抽屜結構樹
- `docs/SPEC_ZDR_HARD_ISOLATION_2_0.md` : 四圖一表頂層架構白皮書
- `diagrams/01~05_*.mmd` : 純圓括號 Mermaid 圖紙庫
- `src/runner.py` : Track A `ZDRHardIsolationV2Runner` 四步閉環執行器
- `src/kernels/zdr_v2_sram_kernel.py` : Track B1 `ZDRV2SRAMKernel` 微秒級 SRAM 算子 (`<= 1.85 us`)
- `src/engine/zdr_hard_isolation_v2_engine.py` : Track B2 `ZDRHardIsolationV2Engine` 核心防禦與業務引擎
- `tests/test_closure.py` & `tests/run_test_task.py` : 四大門禁與 50/50 黑盒驗收
