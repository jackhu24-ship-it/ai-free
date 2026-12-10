全階段資源調配與防禦矩陣表 (`TABLE_01_DEFENSE_MATRIX`)

| 階段 (Phase) | 目標任務 | 運算資產 / 路徑 | 防禦與治理機制 | 驗收標準 |
| :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | 指令解析與規格校驗 | `src/engine/kernels/` | 零容忍參數驗證 (`Zero-Tolerance Tensor & Spec Guard`) | 參數格式 100% 符合 |
| **Phase 2: Staging** | 雙軌代碼落盤 | `G:\我的雲端硬碟\...` | 鏡像沙盒同步保護 (`Mirror Sandbox Sync Guard`) | 檔案結構無損 |
| **Phase 3: Compute** | Triton 核心運算 | 4D 幾何與張量流形 | 顯存動態防衛 (`VRAM Usage < 85%` / `50GB Hard Fuse`) | 運算延遲低於目標閾值 (`<= 1.85 us`) |
| **Phase 4: Governance** | 閉環驗收與結案 | `C:\Users\user\mirror_sandbox` | ZDR 物理銷毀 (`0xAA -> 0x00`) 與 Git Audit 簽核 | 輸出 `[ ALL 4 TASKS PASSED - PRODUCTION READY ]` |
