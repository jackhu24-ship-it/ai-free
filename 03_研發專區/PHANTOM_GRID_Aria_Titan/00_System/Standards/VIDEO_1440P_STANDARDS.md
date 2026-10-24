# 🎬 PHANToM Grid :: 1440P 2K 影音母帶與幾何排版標準手冊 (STD-VIDEO)

> **主責單位**：⚡ 第三辦公室 (自動化流水線與雙軌沙盒處) ✕ 指揮所海關總署  
> **法定立憲**：[ RATIFIED BY: 🎖️ SUPREME COMMANDER JACK HU ✕ 👩‍💼 COMMANDER XIAOMI (2026-10-25) ]  
> **版本**：v4.0（統帥親裁定板雙旗艦模板立憲版）  
> **適用場景**：全球頂級黑客松、Devpost 競賽、WebXR 空間展示、TUI 錄製、官方技術路演母帶

---

## 🎖️ 一、全軍官方動態擴充模板庫總表指針 (Dynamic Templates Ledger)

> **動態擴充天條**：奉最高統帥 Jack Hu 聖諭，**全軍展示影片模板將隨實戰持續無限演進與動態擴充（$1 \dots N$）**。  
> **👉 全軍模板註冊總表指針**：`03_研發專區/PHANTOM_GRID_Aria_Titan/00_System/Templates/VIDEO_TEMPLATES_REGISTRY.md`  
> 全軍面對展示影片（`05_DemoVideo_1440P`）製作時，統一調用已在總表註冊之法定模板（目前已定板 TEMPLATE-01 與 TEMPLATE-02，持續擴充），嚴禁私自發明未審查之版面：

### 🏛️ 模板一：終端日誌 ✕ 靜態四卡 ✕ 42pt 底置單行字幕 (TEMPLATE-01-TERMINAL-LOGS)
- **專屬適用**：底層微內核、Rust/Triton 算子、純後端 Agent 協同、CLI 控制台與演算法競賽。
- **核心幾何排版**：
  - **左側終端區**：終端標題 `30pt` 科技青、日誌串流 `25pt`（Consolas 等寬，垂直步進 70px）、當前步驟藍底高亮塊（`#102037`）配青色三角指針。
  - **右側遙測卡**：垂直四等分指標卡片（`36pt` 大字高亮），垂直間距 20px。
  - **底部字幕安全區**：左翼橙色標頭 `25pt`、右翼音軌標籤 `20pt`、中間白字單行全景逐字稿 `42pt`（嚴禁折行）、左下統帥銘牌 `28pt`。

---

### 🥽 模板二：雙欄實時動態遙測 ✕ 60Hz 示波儀 ✕ 焦點卡片廣播 (TEMPLATE-02-DYNAMIC-HUD)
- **專屬適用**：WebXR、空間運算、AI Agent 具身智能、多模態交互、硬體級高頻即時系統（Meta VR、Robotics、Omni-Hand、Spatial Workbench）。
- **通用生成器腳本指針**：`03_研發專區/PHANTOM_GRID_Aria_Titan/00_System/Templates/template_02_dynamic_telemetry_hud.py`
- **核心幾何排版（2560x1440 2K QHD 滿血視口）**：
  - **左欄 55%（三階動態焦點卡片組）**：
    - 頂部階段標籤：`[TAG] ➔ STEP X/3`（`24px`，青色等寬）
    - 主標題 `h1`：`54px` 加粗 900；副標題 `h2`：`28px` 亮天藍
    - 焦點卡片 `[ACTIVE]`：琥珀金 `10px` 左側粗邊框，標題 **`32px`** 琥珀金，說明 **`26px`** 純白（行高 1.4，內縮 48px，徹底消滅畫面空洞）。
    - 未激活卡片：深灰藍 `10px` 左側粗邊框，標題 `30px` 淺灰，說明 `25px` 暗灰，透明度 0.55。
  - **右欄 45%（實時動態遙測戰情 HUD 儀表板）**：
    - 頂部大標：`LIVE SYSTEM TELEMETRY`（**`28px`** 亮青等寬）+ 呼吸動態綠燈（`16px`）+ `● 60Hz DYNAMIC` 標章。
    - 分區標題：`24px` 加粗亮白。
    - **鐡灰色標籤欄位 (`.hud-lbl`)**：**鎖定 `26px`**（加粗 700 等寬科技字，高對比不模糊，統帥親裁定板）。
    - **核心參數與動態數值 (`.hud-val`)**：**`32px`** 粗體跳動（綠/青/金/白實時微幅抖動）。
    - **實時動態示波波形儀 (Oscilloscope Canvas)**：`800x48px` 實時 60Hz 滾動繪製手勢追蹤信號流。
    - 安全邊界：ASIL-D 50.0 GB 硬熔斷邊界監控（紅）+ 當前顯存即時跳動（綠）+ 2-Pass ZDR `0.000000 MB` 置零。
    - 通道驅動：L1~L4 萬能操控手實時狀態（`24px` 標籤與狀態高頻跳動）。
    - 官方門禁鋼印：`[✅ VERIFIED]` 翡翠綠高亮底框（標籤 `22px`，鋼印 `24px`）。
  - **底部廣播提詞字幕區 (Subtitle Streamer Bar)**：
    - 獨立青色高光外框（`border: 2px solid #00f0ff`），左側標籤 `🎙️ NARRATION`（`28px` 亮青黑底），中間字幕 **`38px`** 加粗純白，逐句鎖相。
  - **最底端統帥避雷銘牌 (Footer Safe Area)**：
    - 等寬銘牌文字 **`35px`** 亮白等寬大字，保留 $\ge 105\text{px}$ 避雷安全帶，完全免疫播放器進度條遮擋。

---

## ⚡ 二、影音規格與零閃光天條 (Video Specs & Zero-Flash Invariant)

| 指標項目 (Metric) | 規範標準 (Standard Spec) | 臨界容許上限 (Hard Boundary) | 防禦處置 (Action) |
| :--- | :--- | :--- | :--- |
| **解析度 (Resolution)** | **$2560 \times 1440$ (1440P 2K QHD)** | 嚴禁低於 $1920 \times 1080$ | 錄製視口與畫布雙重鎖定 `2560x1440`，杜絕 1/4 萎縮 |
| **畫面更新率 (FPS)** | **60 FPS** (流暢無撕裂) | 最低 30 FPS | 丟幀率超過 $0.5\%$ 觸發重新渲染 |
| **視頻編碼 (Codec)** | **VP09 / AV01 / H.264 High Profile** | 碼率 $12 \sim 18\text{ Mbps}$ | 壓縮失真超過 PSNR 42dB 強制重壓 |
| **音頻規格 (Audio)** | **Edge-TTS / 48kHz Stereo AAC** | 毫秒級時間軸對齊 ($\Delta t \le 15\text{ms}$) | 影音非同步強制時鐘對齊重排 |
| **白光閃爍 (Zero-Flash)** | **0 個純白影格 (RGB `255, 255, 255`)** | 容許上限：$0$ 影格 | 注入 `-ss 0.350` 物理切除 `about:blank` 白幀 |

---

## 🛡️ 三、海關審計驗收核發標準 (Customs Gate-Before-Ship)

- **審查單位**：秘書處小米 ✕ 海關安檢署
- **驗收門禁**：
  1. 解析度確證 $2560 \times 1440$ 且無色彩斷層、無 1/4 視口萎縮。
  2. 垂直內容覆蓋率實測 $\ge 78\%$，消除右側或底部任何空洞死灰。
  3. 模板二鐡灰色標籤字級確證 $\ge 26\text{px}$，橙色框標題確證 $\ge 32\text{px}$、內文確證 $\ge 26\text{px}$。
  4. 影格過渡檢驗確證白光閃爍影格數為 $0$。
  5. 雙簽放行並生成官方收執 `PG-RECEIPT-VIDEO-1440P-0x...`。
