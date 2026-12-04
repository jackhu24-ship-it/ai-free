# PG-MOD-86 :: `MOD_HACKATHON_DAILY_ANCHOR_SS`
> **黑客松日常場景錨定與反理論化亮點轉譯引擎** (`v1.0.0-SS` | Domain: `HUD_PITCH_PROVOST`)

## 一句話白話口令（零背誦）
貼上任何比賽網址文字或題目簡章，直接說：
- **「新比賽」** / **「賽事轉模組」** / **「考題連生活」** / **「找比賽亮點」** / **「包裝賽題」**

## 核心工作流（4 階段 + Build-Ship-Shape）
1. **Phase 1 攝取 (`ContestIngressParser`)**：從雜亂網頁/規則文字自動抽取賽事名、截止日、賽道、必用 API 與評分權重。
2. **Phase 2 動作剝殼 (`ActionPrimitiveExtractor`)**：把技術名詞還原成人類日常動作（如 Multi-Agent → 同時跑腿問多人）。
3. **Phase 3 生活錨定與反理論門禁 (`DailySceneTranslator` + `AntiTheoryGate`)**：
   - 配對 ≥3 個「不能出錯的日常高痛點場景」（用藥安全、防詐煞車、老家電走火前哨、合約掃雷、跑腿助手）。
   - **硬門禁**：封面與前 30 秒 **0 個底層架構術語**、敘事 **70% 痛點與實測 / 30% 技術護城河**、架構折疊 **≤ 3 箱**。
4. **Phase 4 三位一體接線與 ZDR 清零 (`build_trio_battle_pack` + `wipe_buffer_3pass_zdr`)**：
   - 自動輸出 `MOD_72`（黃金路徑）、`MOD_74`（三箱圖）、`MOD_73`（演說稿）標準交接包，並內嵌 **Build → Ship → Shape** 執行清單。
   - 執行真實 3-Pass ZDR（`0xAA -> 0x55 -> 0x00`）清零原始暫存緩衝區（殘留 `0.00 MB`），核發 WORM SHA-256 收執。

## 快速執行
```bash
python src/engine/runner.py < contest_rules.txt
python tests/test_closure.py
python tests/run_test_task.py
```
