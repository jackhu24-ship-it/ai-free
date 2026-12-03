# Table 01: Defense Matrix (全階段資源調配與防禦矩陣表)
## MOD_C1_UI_TELEMETRY_BRIDGE :: PHANToM Grid Four-Phase Lifecycle

| 執行階段 | 核心組件 | 記憶體 / 算力上限 | 關鍵門禁指標（Pass Gate） | 異常與熔斷處置機制 |
| :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress**<br>ChronoForensicsRunner._phase1 | 遙測 ingest 服務<br/>(WebSocket/gRPC) | < 64 MB<br/>vram_gb <= 50.0 | • `vram_gb <= 50.0` 且路徑鎖定於沙盒<br/>• Schema 完整性檢查<br/>• ZDR 驗證簽章 | 立即觸發 MemoryError 並阻斷後續管線<br/>· 拒絕不明來源 Protocol<br/>· 強制 ZDR pre-distill 檢查 |
| **Phase 2: Staging**<br>ChronoForensicKernel.seal_anchor | 格式轉換與緩衝區建立 | < 128 MB | • 格式轉換成功 (JSON ↔ DataSchema)<br/>• 白名單精準對位<br/>• `.crossing_tmp` 原子替換 | 偵測到時間戳倒流或斷鏈即拒絕簽發<br/>· 強制預檢 .crossing_tmp 快取 | 
| **Phase 3: Compute**<br>ChronoForensicKernel.evaluate_with_damping | 非同步渲染與 PDF 生成 | 單次運算 ≤1.85ms<br/>FlexChart DirectX 繪圖 | • 延遲 <= 1.85ms<br/>• 1.35x剛性阻尼係數啟用<br/>• Pure ASCII 輸出檢查 | 延遲超標或發散時觸發 ASIL-D 狀態回滾<br/>· 嚴禁非ASCII字符輸出<br/>· 即時觸發 2-Pass ZDR | 
| **Phase 4: Governance**<br>ZDR2PassWiper & FoundFootageHUD | 報告輸出與記憶體清理 | 零殘留（0.00 MB） | • 0xAA -> 0x55 -> 0x00 雙次覆寫<br/>• WORM 收執落盤<br/>• UI操作審計日誌 | 鎖定唯讀權限並向母庫上報警報<br/>· 物理銷毀前強制掃描敏感數據<br/>· WORM SHA-256 收執永不篡改 | 

---

## 總管註記
- **進階門禁**: 所有 Phase 中的 VRAM 閾值均嚴格鎖定 `50.0 GB`，超標即刻熔斷，並觸發 `fuse_tripped` 狀態轉換。
- **雙軌防禦**: 每一階段均同時檢查「硬體熔斷」與「軟體Schema驗證」，雙重保障確保系統零腦裂、零越權、零數據殘留。
- **ZDR 終局**: Phase 4 結束後，所有渲染緩衝區必須經過 `0xAA -> 0x55 -> 0x00` 3-Pass DoD 物理覆寫，殘留必須精確為 `0.00 MB`。
