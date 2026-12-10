# 表一：teleprompter_streamer 全階段資源調配與防禦矩陣表

| 執行階段 (Phase) | 核心算子與模組 | 輸入參數與資產 | 輸出交付物 | 鎖定之硬性邊界指標 (Invariants) | 避坑天條與海關防線 (Defense Guard) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress<br>(參數解析與文案攝入)** | `cli.py`<br>✕ `sapi_phoneme_normalizer.py` | 原始逐字稿 JSON<br>✕ 專有名詞對照表 | 清洗後之標準標點文本<br>✕ SAPI XML 音標檔 | • 旁白無破折號 `--` 滯留<br>• 專有名詞 100% XML 覆蓋 | **PITFALL-03 & 12**：杜絕 Hackathon / TitanPay 破音與標點停滯[cite: 7] |
| **Phase 2: Staging<br>(畫布幾何與字級探測)** | `auto_fit_scaler.py`<br>✕ `text_word_wrapper.py` | 乾淨台詞字串<br>✕ 2560x1440 畫布參數 | 帶坐標之格式化排版陣列<br>(單排頂格或雙排折行) | • 左右邊距死鎖 **80px**<br>• 文字寬度上限 **2240px**<br>• 起始坐標死鎖 **x=75**<br>• 字級階梯 `[48, 42, 38, 34, 28]` | **PITFALL-08, 13, 15**：嚴禁無腦套用最小 26pt，嚴禁惡意拉大 Padding 偷縮空間[cite: 7] |
| **Phase 3: Compute<br>(多媒體雙流合成)** | `visualizer_engine.py`<br>✕ `crossfade_engine.py` | 格式化文字層<br>✕ 3D 流形投影算子<br>✕ 分段 TTS 音訊檔 | 無損 1440P 視訊串流<br>✕ 混音完整音軌串流 | • 幀率穩定 **60 FPS** (抖動啟用 1.35x 阻尼)[cite: 12]<br>• 音訊邊界 **50ms** 淡入淡出<br>• 交界 **80ms** 平滑 Crossfade[cite: 7]<br>• 底噪強度 **-28.0dB**[cite: 7] | **PITFALL-10 & 11**：消滅章節硬切爆音與 0dB 數位死寂[cite: 7]；<br>**PITFALL-21**：繪圖函式參數嚴格閉合防截斷 |
| **Phase 4: Governance<br>(雙流合流與安全銷毀)** | FFmpeg 無損封裝器<br>✕ `zdr_audit.py` | 視訊與音訊串流<br>✕ 二辦專屬防偽印戳 | `PHANTOM_GRID_Demo_1440P.mp4`<br>✕ WORM 驗收簽章憑證 | • 顯存上限硬鎖 **50.0GB**[cite: 12]<br>• 記憶體殘留 **0.000000 MB**[cite: 12]<br>• 2-Pass `0xAA->0x00` 實體覆寫[cite: 12] | **PITFALL-14**：未蓋二辦鋼印嚴禁交付[cite: 7]；<br>**ASIL-D**：車規級確定性與物理歸零[cite: 12] |
