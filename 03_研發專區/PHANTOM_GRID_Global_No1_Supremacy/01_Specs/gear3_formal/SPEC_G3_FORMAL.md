# 裝備三子 SPEC：Z3 狀態機形式化檢查

> 圖見 `mmd/`。對象：`track_a_runner/runner.py` 的 `TRANSITIONS`。

## 表一 性質與邊界
| 編號 | 性質 | 類型 |
| :--- | :--- | :--- |
| P1 | DISPATCHED 只能從 AUDIT_GATE 進入 | 單步 |
| P2 | COMPUTING 只能從 SPEC_FIRST 進入 | 單步 |
| P3 | ERROR_CIRCUIT_BREAKER 只能回 SPEC_FIRST | 單步 |
| P4 | 無死鎖（每個狀態都有出路） | 單步 |
| P5 | 所有狀態可從 STANDBY 到達 | 路徑 |
| P6 | 所有狀態可回到 STANDBY | 路徑 |
| P7 | 不經 TESTING_GATE 無法到 DISPATCHED | 路徑 |
| P8 | 不經 AUDIT_GATE 無法到 DISPATCHED | 路徑 |

| 邊界 | 說明 |
| :--- | :--- |
| 完備性 | 8 狀態圖最短路徑 <= 7，k=8 展開對可達性完備 |
| 模型與代碼 | 證明的是「由轉移表建的模型」；以差分測試（64 組 s,t）與變異測試連結 |
| 未涵蓋 | GPU/Rust 記憶體安全、ZDR、時間性質、顯存熔斷（僅做邊界差分測試，非證明） |
| Lean 4 | 本機未安裝 lean，**本模組不做任何 Lean 證明宣稱** |
