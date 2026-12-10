# 📊 表一：`PG-MOD-29-SELF-EVOLVE` 硬體資源邊界與混沌防禦矩陣 (`TABLE_01_DEFENSE_MATRIX`)

| 防禦維度 / 算子模組 | 標稱物理指標 (Nominal Target) | 硬性熔斷閾值 (Hard Limit) | 混沌故障注入場景 (Chaos Injection) | 自動化防禦與自癒機制 (ASIL-D Mitigation) |
| :--- | :--- | :--- | :--- | :--- |
| **Track B1: RLVR GRPO SRAM 算子** | `<= 1.20 us` | `<= 1.85 us` | 大規模 Rollout 張量突發抖動 | 預分配連續 `float32` 緩衝區 + 50 次 JIT 預熱 (`Rule 81`) |
| **Track B2: 左右腦策略更新漂移** | `Advantage L2 <= 0.85` | `Drift Ratio <= 1.35x` | 獎勵駭客 (Reward Hacking) 或梯度爆炸 | 自動觸發 `1.35x` 剛性幾何阻尼夾斷 (Rigid Drift Clamping) |
| **沙盒驗證器 (Sandbox Verifier)** | 確定性數學與 AST 斷言 `100%` | 零非法語法逃逸 (`0 Escape`) | 注入除以零、NaN/Inf 或惡意迴圈腳本 | 確定性沙盒隔離攔截並轉化為 `-1.0` 負樣本懲罰訊號 |
| **VRAM 顯存安全防線** | `<= 8.50 GB` | `50.00 GB` (`LAW-ENG-02`) | 模擬 `64.0 GB` 顯存溢出混沌攻擊 | 毫秒級觸發 `[E-STOP: VRAM_HARD_MELTDOWN_50GB]` 物理切斷 |
| **ZDR 零殘留雙重物理銷毀** | `0.00 MB` 殘留 | `0.0000 MB` (`LAW-ENG-05`) | 演化中途異常中斷或權重快取殘留 | 強制 `finally` 執行 `0xAA -> 0x00` 雙重位元組覆寫並驗證歸零 |
