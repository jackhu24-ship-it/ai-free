# TABLE 01: Resource Allocation & Defense Matrix for PG-MOD-SENSOR-COSMOS-DREAM

| 執行階段 (Phase) | 核心算子與模組 (Module / Kernel) | 資源與參數配置 (Resource Spec) | 致命失分/故障模式 (Anti-Pattern) | 門禁守衛與防禦標準 (Hard Gate) | 阻尼與修正策略 (Damping & Recovery) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | Sensor Stream PTP Receiver | 1000Hz 採樣率，時間預算 $\le 50\,\mu\text{s}$ | 感測器丟包、時鐘相位嚴重漂移 | 時鐘抖動 $\le 50.0\,\mu\text{s}$，零壞幀 | 啟動 1.35x 時間窗幾何擴展阻尼 |
| **Phase 2: Staging** | Idle Latency Watchdog | 怠速判定門檻值 $= 5000\,\text{ms}$ | 誤判怠速狀態，搶佔即時運算算力 | 連續無指令空窗達標後才啟動 | 即時任務中斷訊號介入，$< 10\,\text{ms}$ 釋放資源 |
| **Phase 3: Compute** | Cosmos Chaos Dreamer (`PG-MOD-17`) | 10,000 次混沌物理演變推演 | 虛擬數值爆炸發散、梯度崩潰 | 虛擬自殘收斂 Loss $< 0.05$ | 限制秩矩陣 $r=8$，$\alpha=16$ 抑制發散 |
| **Phase 4: Governance**| 2-Pass ZDR Memory Purge | 雙重位元（`0xAA` $\to$ `0x00`）實體覆寫 | 感測器暫存殘留、LoRA 權重指針未釋放 | 殘留量嚴格 $= 0.00\,\text{MB}$，WORM 簽章 | 強制實體覆寫並切斷檔案引用 |
