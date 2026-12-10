# 🏛️ PHANToM GRID :: `MOD_AUTONOMOUS_HACKATHON_DIRECTOR` (AI 賽事全自動影片與 Demo 劇場導演引擎)

> **模組代號**：`MOD_AUTONOMOUS_HACKATHON_DIRECTOR` (`mod_autonomous_hackathon_director` / `hackathon_director`)  
> **核心指標**：-14 LUFS 廣播級語音響度鎖相與 Title Safe (110px~135px) 100% 合規校驗  
> **驗收標語**：`[ ALL 3 MODULES & 12 TASKS PASSED - PRODUCTION READY ]`

## 📂 七大黃金抽屜結構樹
- `docs/SPEC_AUTONOMOUS_HACKATHON_DIRECTOR.md` : 四圖一表頂層架構白皮書
- `diagrams/01~05_*.mmd` : 純圓括號 Mermaid 圖紙庫
- `src/runner.py` : Track A `AutonomousHackathonDirectorRunner` 四步閉環執行器
- `src/kernels/hackathon_director_sram_kernel.py` : Track B1 `HackathonDirectorSRAMKernel` 微秒級 SRAM 算子 (`<= 1.85 us`)
- `src/engine/hackathon_director_engine.py` : Track B2 `HackathonDirectorEngine` 核心防禦與業務引擎
- `tests/test_closure.py` & `tests/run_test_task.py` : 四大門禁與 50/50 黑盒驗收
