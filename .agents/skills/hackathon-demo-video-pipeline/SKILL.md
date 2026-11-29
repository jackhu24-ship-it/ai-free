---
name: hackathon-demo-video-pipeline
description: 好萊塢 1440P 演示影片全自動流水線與母版模板 (MOD-CINEMA-SUPREME x STD-CINEMA-1440P)。當需要製作黑客松、賽事、路演或技術交付之 2~3 分鐘展示影片時觸發。採用 2560x1440 QHD 60FPS、純向量大字級 HUD 架構藍圖、Edge-TTS/SAPI 語音 0.00ms 毫秒級鎖相、-28dB 連續科技底噪墊音、底部 110px 避雷 Title Safe Area，直出標準 1440P MP4 並雙向固化回流 G 槽金庫總庫。
---

# 🎬 hackathon-demo-video-pipeline：好萊塢 1440P 動態實機展示影片全自動流水線 (v7.0 Master Edition)

> **所屬辦公室**：第三辦公室（落地模組工廠與考驗驗收）  
> **依據憲法**：憲法第 5 條、Rule 65、Rule 86、Rule 87、Rule 92~95、**Rule 172 做好的真諦・先驗肉眼自檢天條**  
> **全域可執行母版**：`00_System/Templates/Hollywood_1440P_Video/hollywood_1440p_demo_video_template.py`  
> **版本**：v7.0 (2026-11-15 最高統帥親頒立憲 ✕ 小米雙簽核准通過 ✕ 好萊塢 1440P 終極範本)  

---

## 📌 何時觸發本技能
當使用者或任務出現以下任一需求時主動調用：
- 「幫我做賽事 Demo 影片 / 展示影片」
- 「把成果錄成 1440P 影片交卷」
- 「依照好萊塢規格產生路演影片」
- 「製作黑客松 1~3 分鐘實機演示影片」
- 「把今天做影片規劃做模板」


---

## 🚨 四大實戰巨坑與除錯防禦全書（The 4 Pitfall Post-Mortems）

### 坑 1：Pillow RGB 畫布 4 元組 Alpha 穿透遮蔽陷阱 (RGB 4-Tuple Alpha Collision)
- **踩坑現象**：在 `Image.new("RGB")` 的畫布中，直接傳入帶透明度的 4 元組色彩 `fill=(16, 185, 129, 45)`，試圖繪製半透明翡翠綠遮罩。
- **致命後果**：Pillow 的 RGB 模式**不支持 4 元組 Alpha**，底層會直接截斷/靜默當成完全不透明純綠色 `#10B981` 繪製！整個綠色色塊覆蓋畫面中央，把裡面的綠色文字全部吃掉，統帥第一時間反饋「紅色標式區看不到文字呀，要做透點」！
- **鐵律解法**：
  ```python
  # ❌ 錯誤用法：RGB 模式傳入 4-tuple RGBA 會被靜默視為不透明纯色
  draw.rectangle([x1, y1, x2, y2], fill=(16, 185, 129, 45))

  # ✅ 正確做法 A（輕量推薦）：深炭青底色 + 發光綠外框 + 雙色高對比文字
  draw.rectangle([x1, y1, x2, y2], fill=(12, 28, 30), outline=(52, 209, 153), width=2)
  draw.text((tx1, ty), "STATUS: ", fill=(148, 163, 184), font=font_status)       # 柔光石板灰
  draw.text((tx2, ty), "[STABILIZED]", fill=(251, 191, 36), font=font_status)    # 璀璨高亮金
  draw.text((tx3, ty), "FULL PIPELINE CONNECTED", fill=(255, 255, 255), font=font_status) # 純白大字

  # ✅ 正確做法 B（真 Alpha 毛玻璃）：建立 RGBA 圖層使用 alpha_composite
  overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
  ov_draw = ImageDraw.Draw(overlay)
  ov_draw.rectangle([x1, y1, x2, y2], fill=(16, 185, 129, 45), outline=(52, 209, 153, 255), width=2)
  img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
  ```

---

### 坑 2：底部安全邊距踩雷與播放器進度條遮擋 (Title Safe Area 110px Buffer)
- **踩坑現象**：舊版規格將字幕條座標設在 `[40, 940, 1880, 1050]`（容器底緣距離畫面底緣僅 30px）。
- **致命後果**：秘書長小米一針見血指出「底部安全邊距踩雷（Title Safe Area 違規）」。在 YouTube、Loom 或播放器全螢幕播放時，只要用戶滑鼠一動，播放器控制列、進度條、暫停鈕、時間戳與影片標題會 100% 完整遮蓋住第一行與第二行英文講稿！
- **鐵律解法**：
  - **底緣 110px 絕對安全避雷區**：字幕容器底緣絕對嚴禁超過 `y=970`（`y > 970` 為致命紅線），畫面底緣至容器底緣強制保留 `1080 - 970 = 110px` 廣播級避雷區。
  - **精確幾何坐標**：
    - 字幕框：`[40, 785, 1880, 970]`（高度 185px，足夠容納金黃標頭 + 38pt 雙行大字講稿）。
    - 上方主儀表板卡片底緣：一律精準收在 `y <= 765`（留出 20px 俐落間隔）。

---

### 坑 3：字幕「微型字體病」與低對比度陷阱 (Micro-Font & Low Contrast)
- **踩坑現象**：舊版字幕採用 20pt~26pt 字級，且字體偏暗灰藍/消光灰，字重太細。
- **致命後果**：評審在手機、平板或投影幕上根本看不清楚，需要瞇著眼看；在評審快速刷片（每部只有 1~2 分鐘注意時間）時，微型講稿形同虛設。
- **鐵律解法**：
  - **字級標準強制拉大至 38pt~40pt Bold**（絕不低於 36pt）。
  - **文字色彩鎖定純白高對比 `#FFFFFF` 或電光青 `#38BDF8`**，字重一律為 Bold。
  - 說話者標頭採用金黃色 `(251, 191, 36)`（Gold `#FBBF24`）20pt 粗體，層次清晰、字字入腦。

---

### 坑 4：頂部導航混雜擠壓與左右不對稱置中陷阱 (Header Primary/Secondary Area Collision & Lopsided Margins)
- **踩坑現象**：原先頂部將專案名稱、副標與衝刺銘牌全部塞在同一個單一條狀區內，且銘牌文字邊距寫死固定數值，導致右側邊距比左側大好幾倍（如 20px vs 134px），統帥親自糾正「主要區域和次要區域要分的清楚，並且紅色標式的區域字體要置中且左右間距要相等」。
- **致命後果**：主要與次要區域視覺混成一團，銘牌歪一邊，缺乏國際頂級工程的精密幾何感。
- **鐵律解法**：
  ```python
  # 1. 實體垂直雙分隔線解耦 (x=1370)
  draw.line([(1370, 20), (1370, 115)], fill=(51, 65, 85), width=2)
  draw.line([(1372, 20), (1372, 115)], fill=(30, 41, 59), width=2)

  # 2. 左側主要區域 (寬 1330px)：專案標題 + 科技青霓虹線 (#00E5FF)
  draw.line([(40, 118), (1350, 118)], fill=(0, 229, 255), width=2)

  # 3. 右側次要區域 (寬 510px)：週次銘牌 + 琥珀金霓虹線 (#F59E0B)
  draw.line([(1380, 118), (1880, 118)], fill=(245, 158, 11), width=2)

  # 4. 次要銘牌文字 100% 絕對幾何居中 (左右邊距嚴格相等)
  badge_w = 460
  badge_x1 = 1395
  tb = font_badge.getbbox(badge_text)
  tw = tb[2] - tb[0]
  # 左右對稱內邊距計算：
  badge_text_x = badge_x1 + (badge_w - tw) // 2
  ```

---


### 坑 5：語音與字幕盲目均分導致 2 秒延遲脫節巨坑 (Uniform Division Subtitle Lag & Phase-Lock Invariant)
- **踩坑現象**：將整個幕次（Act）的 3 句話一次丟給 TTS 合成單一長音訊，並用 `frames_per_sub = total_frames / 3` 將畫面時間平均切成 3 等分。
- **致命後果**：每句話字數長短不一（例如句 1 需 10.8 秒，句 2 僅 6.7 秒）。平均切分導致時間軸嚴重漂移，語音早已進入下一句 2 秒多，畫面字幕卻仍卡在上一句！統帥親自糾正：「講下一句時先有聲音才有字幕，好像 DELAY 2 秒才有字幕」！
- **鐵律解法（句子級毫秒咬合流水線 Phase-Locked Audio-Subtitle Pipeline）**：
  1. **句子級獨立合成與精確時長測量**：每一句話以單一 segment 獨立調用 Edge-TTS 合成，並透過 `ffprobe` 獲取以毫秒為精度的物理音訊長度 `dur_i`。
  2. **0.25 秒專業播報氣口 (Acoustic Breath Gap)**：在句子之間插入 `0.250s` 立體聲微靜音（`anullsrc=r=48000:cl=stereo`），尾聲保留 `1.20s` 緩衝留白，並使用 `ffmpeg concat filter` 零失真拼合音訊。
  3. **視訊影格與發聲起點 0.00ms 絕對鎖死**：影格字幕判斷直接依據 `seg_start <= current_sec < display_end`，當語音吐出第一個音節的瞬間，字幕同格同步點亮切換，達成 **0.00ms 延遲**！

---

## 🏆 七大廣播級防禦鐵律（Seven Broadcast-Grade Golden Rules）

| 項目 | 規範標準 | 數值與參數 | 違規致命後果 |
| :--- | :--- | :--- | :--- |
| **1. 底部 Title Safe Area** | 距底緣保留至少 110px 避雷安全區 | 字幕框底緣 `y <= 970`，主卡片底緣 `y <= 765` | 播放器進度條/暫停鈕 100% 遮擋講稿字幕 |
| **2. 講稿字幕對比度與字級** | 38pt~40pt 粗體、純白 `#FFFFFF` | 字體 `arialbd.ttf` 38pt，標頭金黃 `#FBBF24` | 評審在手機或投影幕上看不清，產生閱讀疲勞 |
| **3. Pillow RGB 4 元組防護** | RGB 模式嚴禁傳入 4 元組色碼 | 使用深炭青黑 `#0C1C1E` 底色 ＋ 霓虹線框 | 靜默產生不透明純色遮罩，造成黑洞吃字 |
| **4. 頂部雙域解耦與居中** | 主要區（青）vs 次要區（金）＋ 雙垂直線 | 分隔線 `x=1370`，銘牌文字左右邊距 `(W - tw)/2` | 主次混雜失焦、文字靠邊失衡 |
| **5. 文字零重疊動態排版** | 動態計算邊界 `font.getbbox(text)` | `x_next = x + bbox_w + 25`，雙層解耦排版 | 文字互相重疊穿透、Emoji 渲染成無效方框 |
| **6. 講到那指到那動態指引** | 毫秒級時間軸咬合 ＋ 向量指標 | `SentenceBoundary` 精度，霓虹邊框 ＋ `▶ [ACTIVE]` | 評審視覺迷航，不知道語音正在講哪一塊 |
| **7. 極簡時長嚴格控制** | 125~135 英文單字，52~55 秒完成 | 130~140 wpm 穩健語速，預留 5 秒緩衝 | 超過 60 秒上限導致失格或被直接切斷 |

---

## 📐 兩大經典時長版型範本（Video Structure Templates）

### 範本 A：60 秒極限週報版（Weekly Update 60s Sprint）
適用於每週進度更新（如 Colosseum Crypto World's Fair Week 3）：
- **講稿字數**：嚴格 125~130 字。
- **語速控制**：Edge-TTS 沈穩語速（約 52~54 秒完讀），預留 6 秒留白緩衝。
- **四大幕次配置**：
  1. **Act 1 (00:00 - 00:12)**：Introduction & Modular Architecture（模組拓撲概覽）
  2. **Act 2 (00:12 - 00:30)**：Key Achievements & Live Demo（FSM 狀態機與微秒級撮合）
  3. **Act 3 (00:30 - 00:48)**：Challenges Faced & Resolution（衝突仲裁與 20/20 PASS 驗證）
  4. **Act 4 (00:48 - 00:55)**：Looking Ahead & Closing Callout（即將迎戰決賽）

### 範本 B：2~3 分鐘旗艦路演版（Flagship 2~3 Min Demo）
適用於最終決賽或商業路演展示：
- **時長控制**：110 ~ 125 秒。
- **五大幕次結構**：
  1. **Act 1**：典範轉移（Paradigm Shift，人類提示詞疲勞 ➔ 暗廠無人典範）
  2. **Act 2**：零按鍵派工（Autonomous Fan-out，DAG 解析 ➔ 多 Agent 並行編譯）
  3. **Act 3**：Holdout 原則與官方驗證（Official Harness Climax，120/120 全綠通過）
  4. **Act 4**：自動交付與門禁審查（Continuous Delivery，GPG 簽名 ＋ 5 道失格門禁）
  5. **Act 5**：總結與開源代碼（Showcase & Repository，榮譽大盤 ＋ 官方開源倉庫）

---

## 🚀 快速啟動與雙軌固化指令

### 1. 產生展示影片腳本
```bash
# 撰寫腳本時務必遵守四大避雷全書與七大黃金標準
python -X utf8 scratch/generate_demo_video.py
```

### 2. 雙向固化回流 G 槽真身金庫
完工後一律執行雙向同步，恪守 Zero-Desktop Pollution：
```python
import shutil

shutil.copy2(
    r"C:\260728-code\week3_video_build\phantom_grid_week3_update_1080p.mp4",
    r"G:\我的雲端硬碟\AI產出成品總庫\Videos_1080P\phantom_grid_week3_update_1080p.mp4",
)
```

---

## 🛠️ 技術棧要求
- **Python**: 3.10+（支援 `asyncio`, `edge_tts`, `Pillow`）
- **FFmpeg**: 需配置於全域 PATH（支援 `libx264`, `aac`, `concat`）
- **字型庫**: Windows 內建 `arial.ttf`, `arialbd.ttf`, `consola.ttf`, `consolab.ttf`
- **安全邊距**: Title Safe Area 底緣 110px 避雷線強制鎖定
