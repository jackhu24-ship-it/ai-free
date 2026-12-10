# 🎬 PHANToM Grid :: 1440P 2K 影音母帶與幾何排版標準手冊 (STD-VIDEO v4.0)

> **全軍立憲版本**：`v4.0.0-SOVEREIGN-MASTER`（最高統帥 Jack Hu 親裁立憲 ✕ 雙旗艦法定模板鎖定 ✕ 55/45 雙分欄 ✕ 零折行單行字幕 ✕ 2-Pass ZDR 0.000000 MB）  
> **主責單位**：⚡ 第三辦公室 (自動化流水線與雙軌沙盒處)  
> **執法前線**：👩‍💼 秘書處小米 ✕ 海關安檢署  
> **適用場景**：黑客松 Demo 影片、路演簡報、TUI 錄製、官方技術展示、雙旗艦渲染引擎 (`MOD_VIDEO_RENDER_ENGINE-v2.zip`)

---

## 🎖️ 一、影音規格與編碼硬指標 (Resolution & Codec Invariants)

| 指標項目 (Metric) | 規範標準 (Standard Spec) | 臨界容許上限 (Hard Boundary) | 防禦處置 (Action) |
| :--- | :--- | :--- | :--- |
| **解析度 (Resolution)** | **$2560 \times 1440$ (1440P 2K QHD)** | 嚴禁低於 $1920 \times 1080$ | 未達標自動啟動雙三次升頻重繪 |
| **畫面更新率 (FPS)** | **60 FPS** (流暢無撕裂) | 最低 30 FPS | 丟幀率超過 $0.5\%$ 觸發重新渲染 |
| **視頻編碼 (Codec)** | **VP09 / AV01 / H.264 High Profile** | 碼率 $12 \sim 18\text{ Mbps}$ | 壓縮失真超過 PSNR 42dB 強制重壓 |
| **音頻規格 (Audio)** | **Edge-TTS / 48kHz Stereo AAC** | 毫秒級時間軸對齊 ($\Delta t \le 15\text{ms}$) | 影音非同步強制時鐘對齊重排 |
| **顯存邊界 (VRAM)** | **ASIL-D 硬熔斷 $\le 50.0\text{ GB}$** | 絕對不得超過 $50.0\text{ GB}$ | 超限立即觸發硬體級 E-STOP 與 SIGKILL |
| **記憶體抹除 (ZDR)** | **2-Pass (0xAA $\to$ 0x00) 物理清毀** | 殘留必須精確為 $0.000000\text{ MB}$ | 編譯器記憶體屏障，不留任何痕跡 |

---

## 🏛️ 二、雙旗艦法定模板規範 (Dual Flagship Templates)

全軍全面廢除舊版自訂或通用比例，嚴格強制綁定兩大核心模板：

### 1. `TEMPLATE-01-TERMINAL-LOGS` (終端日誌與審查看板)
* **左側終端機區域**：
  - 大標題：`30pt` 等寬字體。
  - 串流日誌：`25pt Consolas` 等寬字體、`70px` 垂直步進（Line Step）。
  - 當前高亮區塊：深藍背景 `#102037` 搭配純向量三角形青色指針。
* **右側遙測看板**：
  - 4 等分垂直結構化指標卡片，數值字級 `36pt`，垂直間距 `20px`。
* **底部字幕安全區 (Bottom Subtitle Zone)**：
  - **嚴格單行逐字稿 (Single-Line Transcript)**：字級 `42pt` 純白 (`#FFFFFF`)，**嚴禁換行折疊**（`\n` 違規即刻阻斷）。
  - 佐以左側橘標 `25pt` (`#F97316`)、右側音訊標籤 `20pt` (`#00F0FF`) 與左下角統帥銘牌 `28pt`。

### 2. `TEMPLATE-02-DYNAMIC-HUD` (動態焦點卡片與 60Hz 遙測 HUD)
* **畫布視口**：`2560x1440` 2K QHD 滿血原生物理視口。
* **嚴格雙分欄比例**：**左欄 55% ✕ 右欄 45%**（比例偏離 0.55 / 0.45 即刻判定違規拒絕）。
* **左欄 (55%) 三階動態焦點卡片**：
  - `[TAG]` 標籤：`24px Cyan`，階層標記 `STEP X/3`。
  - `h1` 主標：`54px`，`h2` 副標：`28px`。
  - 當前選中焦點卡片：**左框 10px 琥珀金 (`#FBBF24`)**、標題 `32px`、正文 `26px`（行距 1.4x、內邊距 `48px`）。
  - 未選中卡片：自動套用 `0.55` 半透明度，視覺層次分明。
* **右欄 (45%) 實時系統遙測 HUD**：
  - 頂部標籤：`LIVE SYSTEM TELEMETRY` (28px Cyan) 搭配 60Hz 動態脈衝指示燈。
  - 動態示波器：`800x48px` 60Hz 動態波形 Canvas。
  - 狀態監控：`50.0GB ASIL-D Guard` ✕ `ZDR 0.000000 MB`。
  - 認證戳記：`[VERIFIED]` 翡翠綠戳記 (`#10B981`, 24px)。
* **底部廣播字幕流光條 (Bottom Streamer Bar)**：
  - 外邊框：`2px solid #00f0ff`。
  - 標籤標記：`NARRATION Badge (28px)`。
  - 動態字幕：`Dynamic Captions (38px)`。

---

## 📐 三、幾何排版防禦天條與三大避坑紅線 (Redline Defenses)

1. **垂直內容覆蓋率 $\ge 78\%$ 天規**：
   - 畫面垂直空間嚴禁空洞死黑，有效視覺總覆蓋率必須達到 $78\%$ 以上（1440P 實測 $87.9\%$）。
2. **卡片大標幾何約束 (Active Card Title 32px > Body 26px 且 $\le 36\text{px}$)**：
   - 嚴格鎖定 Active Card 標題 `32px`，大於正文 `26px`，卡片內邊距必須 $\ge 48\text{px}$。
3. **統帥銘牌 48px 安全隔離帶**：
   - 任何排版在 `Commander Jack Hu` 統帥銘牌四周，必須無條件預留至少 $48\text{px}$ 物理安全隔離空間。
4. **三大避坑紅線 (PITFALL-29 / 30 / 38)**：
   - **`PITFALL-29`**：內部容器內縮 $\ge 6\text{px}$，最外層主邊框排在最後一道 Render Pass 封頂繪製，邊框 100% 無斷裂。
   - **`PITFALL-30`**：頂部橫幅廢除細框嵌套，改採乾淨無框懸浮排布。
   - **`PITFALL-38`**：單行字元 $\le 28$ 字元且右側預留防撞邊距，嚴防文字溢出破框。
5. **單行字幕天條 (Single-Line Transcript Invariant)**：
   - `TEMPLATE-01` 底部 42pt 字幕嚴禁含有任何換行字元 `\n`，徹底消滅雙行折疊擠撞。

---

## 🛡️ 四、海關審計驗收核發標準 (Customs Gate-Before-Ship)

- **審查單位**：秘書處小米 ✕ 海關安檢署
- **驗收腳本**：`python tests/test_closure.py`
- **放行條件（六大關卡 100% 全綠）**：
  1. `[PASS]` 純 ASCII 檔案名稱與交付物檢驗。
  2. `[PASS]` 1.35x 剛性幾何阻尼係數精確對齊。
  3. `[PASS]` ASIL-D 50.0GB 顯存硬熔斷阻斷測試（51.0GB 成功攔截）。
  4. `[PASS]` 2-Pass ZDR (0xAA $\to$ 0x00) 物理清零，殘留精確為 `0.000000 MB`。
  5. `[PASS]` STD-VIDEO v4.0 幾何違規拒絕測試（0.65/0.35 比例、內縮 <6px、標題 <= 內文均成功阻斷）。
  6. `[PASS]` TEMPLATE-01 換行字幕違規攔截測試。
- **合格放行信號**：輸出 `ALL_STD_VIDEO_V4_GATES_PASSED`，並於 `assets/audit_receipts/latest_zdr_receipt.json` 寫入不可篡改 WORM 密碼學憑證！
