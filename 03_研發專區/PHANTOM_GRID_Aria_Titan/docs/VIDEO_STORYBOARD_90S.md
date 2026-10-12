# PHANToM GRID :: 90 秒無失真硬核分鏡與終端演練腳本
> 依據 PHANToM GRID 視訊渲染規範量身打造，專為 4K/60FPS 終端無失真錄製、YouTube 抗壓縮排版與雙語字幕對齊設計。

---

### 1. 錄製環境硬參數規範 (Recording Setup)
- **解析度與幀率**：3840×2160 (4K UHD) @ 60 FPS（強制高碼率以避免 YouTube VP9/AV1 壓縮使文字模糊）。
- **終端配色**：純黑背景 (`#0B0F19`)，高對比螢光青 (`#00F2FF`)、螢光綠 (`#00FFA3`)、警戒紅 (`#FF0055`)。
- **字型設定**：JetBrains Mono / Fira Code，字級 20pt 以上，行高 1.5。

---

### 2. 90 秒分鏡腳本與旁白提詞 (Storyboard & Voiceover)

| 時間軸 | 鏡頭畫面 (Visual Action) | 旁白台詞 (Voiceover Script) | 字幕標籤 (On-Screen Badge) |
| :--- | :--- | :--- | :--- |
| **00:00 - 00:15** | 終端黑屏點亮，執行 `python3 phantom_terminal_hud.py`，全螢幕 HUD 數據躍動，TPS 突破 14,000。 | 「這是 PHANToM GRID。傳統機構結算面臨高延遲與狀態漂移，我們透過 4D 時空幾何約束，將 Solana DvP 推向全新極限。」 | `[STAGE 01] MANIFOLD ANCHORED` |
| **00:15 - 00:35** | 畫面聚焦中央 雙流 NCCL 管線，Stream-A 與 Stream-B 快速同步，顯示 38ms 超低結算延遲。 | 「底層結合 Triton SRAM 加速算子與 Token-2022 Transfer Hook，雙流並行實現雙邊原子劃轉，P95 延遲壓制在 38 毫秒內。」 | `[STAGE 02] NCCL DUAL-STREAM ACTIVE` |
| **00:35 - 00:55** | 注入混沌干擾：終端閃爍黃光警報，模擬 30% 節點離線與 500ms 網路震盪，FSM 狀態切換為 `DRIFT_CONTAINMENT`。 | 「現在注入極端混沌：30% 節點瞬時離線，時空曲率出現漂移。看系統如何應對——」 | `[WARNING] CHAOS DRIFT INJECTED` |
| **00:55 - 01:15** | ZDR 物理熔斷倒數：終端閃紅，瞬間完成 SRAM 記憶體覆寫清零，計時器跳出 78.4 ms。 | 「幾何閥門瞬間觸發 ZDR 物理銷毀。78 毫秒內記憶體清零，徹底阻斷惡意重放，狀態機完成零傷自癒。」 | `[CRITICAL] ZDR PURGED IN 78ms` |
| **01:15 - 01:30** | 終端回歸穩定綠燈，輸出指令完成提示；畫面切至 `phantom_sandbox.html` 免安裝互動網頁，展示流形球體與結算簽名。 | 「喚醒 PHANToM GRID，隨時開窗、隨時接軌。機構級的自主結算樞紐，現已開源就緒。」 | `[READY] OPEN-SOURCE REPO LIVE` |

---

### 3. 自動化終端錄製串接指令 (Linux / macOS / Windows)

```bash
# 1. 建立錄影暫存並設定 4K 縮放比
export TERM=xterm-256color

# 2. 啟動展示腳本
python3 scripts/phantom_terminal_hud.py
```
