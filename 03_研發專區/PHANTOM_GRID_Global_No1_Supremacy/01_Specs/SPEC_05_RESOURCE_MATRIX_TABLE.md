# 表一：全域極限工程邊界矩陣表

| 指標 | 業界一般 | PHANToM Grid 標準 | 驗證測試 | 把關 |
| :--- | :--- | :--- | :--- | :--- |
| 內核迴路延遲 | 10~50 ms | Rust 標量實作，64 關節四元數積分一步：實測 p50≈2.3µs / p99≈4.5µs（ctypes 端到端，本機 CPU，2026-10-21）；Rust 內部均值≈0.22µs。預算 84µs 為目標。**Triton GPU 算子未實測（本機無 GPU）** | test_rust_triton_kernel.py | 一辦 |
| GPU 顯存上限 | 無限制 | 50 GB 硬熔斷 | test_closure.py (circuit_breaker) | 海關 |
| ZDR 殘留 | 垃圾回收滯留 | 0.000000 MB（雙程 0xAA -> 0x00） | test_zdr_zero_residue.py | 一辦 |
| 混沌輪數 | 0~50 | 1,500 輪 | test_chaos_1500_challenge.py | 三辦 |
| 狀態機 | 無 | STANDBY->INGRESS->SPEC_FIRST->COMPUTING->TESTING_GATE->AUDIT_GATE->DISPATCHED | test_state_machine.py | 指揮所 |
| 交付憑證 | 文字 Log | SHA-256 WORM 雙簽 | 08_AuditReceipts | 海關 |