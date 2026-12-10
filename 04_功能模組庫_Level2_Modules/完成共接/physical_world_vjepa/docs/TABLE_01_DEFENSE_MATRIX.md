# 表一：系統資源調配、臨界邊界與防禦矩陣表 (System Boundary & Defense Matrix 2.0)

| 關鍵安全指標 (Key Metric) | 標稱標準 (Nominal) | 警報臨界點 (Warning) | 硬熔斷紅線 (Hard E-STOP) | 防禦阻尼 / 熔斷機制 (Defense SOP) | ASIL 等級 |
| :--- | :---: | :---: | :---: | :--- | :---: |
| **SRAM 微內核延遲** | <= 1.85 us | 3.50 us | > 10.0 us | 換頁阻斷，強制回退靜態快取分配 | ASIL-D |
| **全域顯存佔用 (VRAM)** | <= 28.0 GB | 45.0 GB | >= 50.0 GB | 立即觸發 HARD_MELTDOWN 抱閘鎖死 | ASIL-D |
| **V-JEPA 2-AC 能量損失漂移** | L <= 0.05 | L >= 0.15 | L >= 0.35 | 判定非物理幻覺，丟棄對弈軌跡並重採樣 | ASIL-B |
| **關節碰撞扭矩 (Torque)** | <= 45.0 Nm | 70.0 Nm | > 85.0 Nm | 切換 1.35x 剛性幾何阻尼 / ASIL-D 抱閘斷電 | ASIL-D |
| **端到端循環幀率** | 60 FPS (16.66 ms) | 45 FPS (22.2 ms) | < 30 FPS | 降級模式，自動啟動 1.35x 平滑補償 | ASIL-B |
| **記憶體殘留清理 (ZDR)** | 0.000000 MB | > 0.0001 MB | 任何弱引用未釋放 | 2-Pass (0xAA -> 0x00) 雙重物理覆寫 | ASIL-D |
| **WORM 存證防重放 (Nonce)** | 嚴格單調遞增 | 重複 Nonce 請求 | 雜湊值碰撞衝突 | 重放攻擊即刻攔截拋出 SecurityError | ASIL-D |
