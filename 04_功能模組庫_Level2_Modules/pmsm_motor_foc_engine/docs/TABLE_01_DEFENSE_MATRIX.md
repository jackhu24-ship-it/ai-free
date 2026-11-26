# TABLE 01: Resource Allocation & Defense Matrix for PG-MOD-29-MOTOR

| 執行階段 (Phase) | 核心算子與模組 (Module / Kernel) | 資源與參數配置 (Resource Spec) | 致命失分/故障模式 (Anti-Pattern) | 門禁守衛與防禦標準 (Hard Gate) | 阻尼與修正策略 (Damping & Recovery) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | Phase Current & Torque Parser | 20kHz 採樣率，時間預算 $\le 1.85\,\mu\text{s}$ | 相序接反、電流傳感器失靈、ADC 溢位 | 數據完整性 $100\%$，無非數（NaN） | 自動停機並鎖死上橋臂 PWM |
| **Phase 2: Staging** | Clark / Park Transform Arena | 浮點 SIMD 向量運算，電角度對齊 | 坐標變換奇點、角度反向跳變 | 坐標變換計算延遲 $\le 1.85\,\mu\text{s}$ | 啟動上一週期卡爾曼濾波外推補償 |
| **Phase 3: Compute** | SVPWM & Thermal Damping Kernel | 三相逆變調變，熱模型觀測器 | 轉矩過載（$>85\,\text{Nm}$）、IGBT 燒毀 | 轉矩過載即刻切換 1.35x 剛性阻尼 | 強制將輸出電流限制至額定值 60% |
| **Phase 4: Governance**| 2-Pass ZDR Memory Purge | 雙重位元（`0xAA` $\to$ `0x00`）實體覆寫 | 暫存轉矩殘留、電機未置入 Safe-State | 敏感殘留量嚴格 $= 0.00\,\text{MB}$，WORM 簽章 | 執行物理清零並斷開主繼電器 |
