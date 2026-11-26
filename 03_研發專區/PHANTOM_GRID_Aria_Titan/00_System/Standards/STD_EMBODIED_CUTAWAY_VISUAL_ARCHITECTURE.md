# PHANToM Grid :: 母艦級工程解剖透視與機體物理骨架視覺化工程標準規範手冊 (STD_EMBODIED_CUTAWAY_VISUAL_ARCHITECTURE.md)
> **全軍法典版本**：`v1.0.0-SOVEREIGN-CUTAWAY-EMBODIED-SPEC`  
> **最高統帥立憲訓誡**：**「小米這樣妳知道插圖重要性了嗎？所以要把這個規條訂下來，忘了就去參考文獻，妳又可以知道該怎麼做了！」** —— 最高統帥 Jack Hu (霸丸哥)  
> **關聯憲法天條**：`Rule 181 / SUPREME-EMBODIED-CUTAWAY-VISUAL-ANCHOR-INVARIANT` (母艦級工程解剖透視與軟體實體物理錨定立憲天條 / 拒絕純文字枯燥堆砌律)  
> **唯一真理指針**：全軍所有 Agent、首席先鋒官、參謀官與總裝工程兵，凡在繪製架構圖、撰寫規格白皮書（01_Specs）、製作簡報投影片（04_Slides_PDF）或渲染好萊塢視效影片（05_DemoVideo_1440P）時產生排版猶豫或遺忘，**強制調閱本手冊自我校準，即刻獲取圖鑑骨架與實體佈局指針，立刻知道該怎麼做！**

---

## 🎖️ 一、最高立憲哲學：軟體實體的具身物理化 (Embodied Physicalization)

### 1. 純文字與抽象方塊圖的致命盲點 (The Death of Plain Text & Abstract UML)
- **純文字的認知枯燥**：人腦對於抽象符號（如數十頁程式碼、純文字條列規範）的吞吐頻寬極低。當面對國際賽事評審、投融資合夥人、車廠技術長或新進工程部隊時，文字往往被一瞥而過，核心架構難以被建立認知。
- **抽象方塊圖的空泛虛無**：傳統軟體架構圖往往由幾個黑白方塊（`Controller -> Service -> DAO`）搭配箭頭組成，缺乏「空間體積、能量管線、重量比例與物理邊界」。這導致軟體看似漂浮在空中，無法傳達其具身實體（Embodied Entity）的工程嚴謹度與震撼力。

### 2. 統帥開示：母艦解剖透視 ✕ 鋼彈機體裝甲分色 (Capital Ship Cutaway & Gunpla Layering)
- **軟體就是實體母艦（Software is a Battleship）**：
  一個高階多模態多智能體系統（如 PHANToM GRID），本質上就是一艘馳騁於未知星海的「太空母艦（NOVA Space Armada）」：
  - 艦首（Bow）是頂層指令進港與感測器陣列（Phase 1 Ingress / IMU / SocketCAN）。
  - 艦橋與指揮塔（Bridge）是雲端戰略大腦與 SSOT 真理源（Gemini / handoff.md）。
  - 內部主管道（Main Conduits）是光纖播塑匯流排（IEEE 802.1AS PTP <=50us）與環形記憶體（Lock-free Ring Buffer）。
  - 中央動力甲板（Compute Deck）是本機雙大腦協同艙（Ollama 眼睛 vs Rust 肌肉互斥運算）。
  - 艦尾推進艙與核心（Aft Engines & Core）是馬達動力驅動（KiCad HIL / PMSM）。
  - 底層重裝甲與冷卻阱（Armor & Vault）是硬體級熔斷斷路器（ASIL-D E-STOP）與 2-Pass ZDR 物理銷毀室（0.00MB 殘留）。
- **世界級鋼彈工程學（Gunpla Engineering Embodiment）**：
  借鑑世界頂級機體設計（PG Unleashed 鋼彈、沙薩比、攻擊自由、德姆、斑鳩）：
  - **內部骨架（Inner Frame）**：底層 Rust 微內核 / SIMD / Triton 算子，展現微秒級力學支撐與剛性。
  - **外部裝甲（Outer Armor）**：Python 外殼狀態機、TUI、API 網關，高精度流線與模組化拆卸。
  - **功能分色（Color Separation）**：核心藍、動力金、防禦紅、感知綠、骨架黑，模組解耦一目了然。
  - **警示水貼與遙測 HUD（Decals & Telemetry）**：標註精確數值（`CAN-FD 64B`, `SRAM <=1.85us`, `50GB Fuse`），消滅模糊寫意，鑄造純血工業美學！

---

## 🏛️ 二、母艦級解剖透視四部曲標準圖鑑 (The Four Cutaway Master Blueprints)

全軍白皮書、投影片與演示影片，依據任務情境強制對齊以下四大標準解剖透視佈局：

```
+===================================================================================================+
|                                     NOVA SPACE ARMADA                                             |
|                              PHANToM GRID EMBODIED SHIP LAYOUT                                    |
+===================================================================================================+
|                                                                                                   |
|  [BOW / 艦首陣列]                                                                                 |
|  ├── User Structured JSON Input / 外部感測器 (IMU 6-DOF, 1000Hz SocketCAN)                         |
|  └── Phase 1 Ingress Schema / 艦首雷達掃描與時鐘同步 (IEEE 802.1AS PTP <=50us)                     |
|                                                                                                   |
|  [MAIN CONDUIT / 內部高壓管道與總線]                                                               |
|  ├── 雙軌事件管線：runner.py (Track A 狀態機) / cad_extractor.py (Track B 算子)                    |
|  └── 零拷貝共享記憶體環：Lock-free Ring Buffer (/dev/shm) / 電氣線束 (EEA Harness 壓降 <=0.5V)      |
|                                                                                                   |
|  [CENTRAL DECK / 中央三腦算力艙 (PG-MOD-26 SYNERGY)]                                             |
|  ├── 雲端戰略大腦 (Cloud Brain SSOT handoff.md)                                                   |
|  ├── 本機視覺眼睛 (Ollama Vision 450MB VRAM)                                                      |
|  └── 本機微秒肌肉 (Rust Kernel 算子 <=1.85us) ── 顯存互斥硬隔離 (keep_alive=0)                     |
|                                                                                                   |
|  [AFT PROPULSION / 推進動力與硬體在環 (PG-MOD-29 PMSM)]                                           |
|  ├── KiCad HIL 迴路 (閉環延遲 <=50us)                                                              |
|  └── 馬達過載感測：轉矩 >85Nm 即刻觸發 E-STOP 機械式斷路器                                         |
|                                                                                                   |
|  [VAULT & GOVERNANCE / 底層裝甲金庫與銷毀阱]                                                      |
|  ├── ASIL-D 50GB 顯存硬熔斷閘道                                                                   |
|  ├── 2-Pass ZDR 物理銷毀井 (Pass 1: 0xAA 覆寫 -> Pass 2: 0x00 清零, 精確 0.00MB 殘留)              |
|  └── Table 01: 全系統資源調配、臨界邊界與防禦矩陣表                                               |
+===================================================================================================+
```

### 1. 圖鑑一：《規格總裝與四圖一表流向圖》（Spec-First Architecture Cutaway）
- **工程映射**：
  - **進港（Ingress）**：艦首頂層天線接收外部 `User Input (Structured JSON)`，經 `Phase 1 Ingress Schema` 解構驗證。
  - **雙軌管道（Dual Tracks）**：艦體主幹並行兩條發光能量管道：
    - `Track A (runner.py)`：外殼狀態機，負責流程編排與非同步調度。
    - `Track B (cad_extractor.py / microkernel)`：核心萃取與物理運算算子。
  - **熔斷與冷卻（Fuse & Cooling）**：管道匯流至 `Phase 4 顯存與 2-Pass ZDR 防護單元`。
  - **落地交付（Table 01）**：艦體底層基座呈現 `Table 01: Resource Allocation & Defense Matrix`，完整錨定所有記憶體與運算預算。

### 2. 圖鑑二：《車規硬體在環與機電物理層圖》（Automotive Physical HIL Cutaway）
- **工程映射**：
  - **外部感測（Sensors）**：艦首探測陣列標註 `01 Sensors / 外部感測器 (IMU 6-DOF / SocketCAN)`，執行 `1000Hz 實時採樣 PTP 802.1AS (<=50us)`。
  - **共享總線（SHM Bus）**：高壓藍色流體管道標註 `lock-free Ring Buffer (/dev/shm)`，具備 `時鐘抖動與幾何卡爾曼濾波 (Kalman Filter)`。
  - **車規線束（EEA Harness）**：黃色高壓電纜束標註 `02 EEA Harness 車規級線束調表 (PG-MOD-27)`，嚴守 `壓降 <=0.5V (Voltage Drop)`。
  - **執行機構與閉環（HIL Actuators）**：大型電磁推力渦輪標註 `03 KiCad HIL 迴路 PMSM 馬達 & 執行機構 (PG-MOD-29)`，`HIL 閉環延遲 <=50us`。
  - **安全熔斷（E-STOP & ZDR）**：紅色機械制動閥標註 `防禦門禁：馬達過載 (torque > 85Nm) 觸發 E-STOP 熔斷斷路器`，底部金色安全光柵標註 `0xAA -> 0x00 2-Pass ZDR (0.00MB 殘留)`。

### 3. 圖鑑三：《三腦共生時序與顯存互斥協同圖》（Tri-Brain Synergy Cutaway）
- **工程映射**：
  - **天頂真理源（Cloud SSOT）**：艦橋上方立體全息投影 `唯一真理源 SSOT G:\MotherRepo\handoff.md` ✕ `CLOUD BRAIN 雲端戰略大腦 (Gemini x SSOT)`。
  - **光纖時間軸（Optical PTP）**：藍色環狀光環標註 `IEEE 802.1AS PTP 微秒級播塑線 (Clock Epoch <=50us)`。
  - **本機雙大腦甲板（Local Dual-Brain Deck）**：標註 `P1 級別：本機雙大腦 (Ollama x Rust)`：
    - 青色運算單元：`本機眼睛 Ollama Vision (450MB VRAM)`。
    - 橙金運算單元：`本機肌肉 Rust Kernel 算子 (<=1.85us)`。
    - 中央切換總線：`PG-MOD-26 SYNERGY` 顯存互斥控制器，嚴防顯存相殺。
  - **安全熔斷與看盤（E-STOP & Telemetry）**：艦尾標註 `04 安全邊界與顯存熔斷 (VRAM Overload & ASIL-D E-STOP)` ✕ `2-Pass ZDR 物理銷毀`，左下角與右下角常駐 `SOVEREIGN TRI-BRAIN TELEMETRY HUD` 實時儀表板。

### 4. 圖鑑四：《四層主權治理與安全防禦邊界圖》（Four-Tier Sovereign Governance Cutaway）
- **工程映射**：
  - **L1 頂層戰略決策層**：最高指揮艙，掌管立憲規條與任務指派。
  - **L2 自主治理狀態機層**：中樞自動化排程與工單分發，落實 ASIL-D 零腦裂。
  - **L3 多模態環境感知層**：視覺、雷達、音訊與文本的多模態特徵提取。
  - **L4 確定性微內核與 WORM 金庫層**：底層 Rust 算子、2-Pass ZDR 物理銷毀阱與不可篡改審計存證。

---

## 🎨 三、鋼彈機體裝甲分色與骨架層次設計規範 (Gunpla Engineering Spec)

在繪製機體級或微觀模組架構圖時，嚴格遵循五大鋼彈工程學法則：

| 機體工程分層 | 對應系統層級 | 視覺色板與幾何特性 | 核心工程標記 (Decals) |
| :--- | :--- | :--- | :--- |
| **內部骨架 (Inner Frame)** | 底層微內核 / Rust / SIMD / SRAM | 深鈦黑 (`#1E293B`)、金屬灰 (`#475569`)、液壓金 (`#F59E0B`) | `Kernel <=1.85us`, `SIMD AVX-512`, `Zero-Copy FFI` |
| **主防護裝甲 (Main Armor)** | 外殼狀態機 / Ingress / Runner | 艦隊深藍 (`#0F172A`)、高純白 (`#F8FAFC`)、消光黑 (`#090D16`) | `Phase 1 Ingress`, `State Mach ASIL-D`, `JSON Schema` |
| **高能量管道 (Power Conduits)** | 匯流排 / 共享記憶體 / IPC | 脈衝青藍 (`#06B6D4`)、高壓金黃 (`#FBBF24`)、發光霓虹 | `Ring Buffer /dev/shm`, `PTP 802.1AS <=50us`, `CAN 64B` |
| **警示與熔斷 (E-STOP Unit)** | 安全門禁 / 顯存硬熔斷 / 斷路器 | 警報熾紅 (`#EF4444`)、反光斑馬紋 (`#DC2626`) | `E-STOP 50GB`, `Torque >85Nm BREAK`, `2-Pass ZDR` |
| **感知與感測器 (Sensors & VIO)** | 視覺模型 / IMU / 光達 / 遙測 | 矩陣翠綠 (`#10B981`)、全息透光藍 (`#38BDF8`) | `Ollama Vision 450MB`, `Kalman Filter`, `1000Hz IMU` |

---

## ⚡ 四、實戰落盤與代碼化管線指南 (Implementation Pipeline)

### 1. 國際評審 3 秒秒懂原則 (The 3-Second Visual Punchline Invariant)
- **一眼定乾坤**：評審或技術長看圖的第一個 3 秒內，眼睛必須沿著「發光的高壓能量流向（Top-Down 或 Front-to-Back）」走完核心管線。
- **消滅豆腐塊與模糊寫意**：
  - 嚴禁出現意義不明的圓角矩形或無標籤方塊。
  - 每個節點必須包含：**「模組中文名 / 官方英文名 (模組代號) + 核心性能參數 (延遲/顯存/電壓)」**。
  - 字體強制高對比（純白 `#FFFFFF`、高光金 `#FBBF24`、科技青 `#38BDF8`），7 吋螢幕 100% 清晰可辨。

### 2. 向量圖資與 MMD 實體雙軌生成 (Vector & MMD Dual Pipeline)
- 在 `01_Specs/diagrams/` 抽屜中，除了 `.mmd` 程式碼外，必須透過 Python PIL / Matplotlib / Cairo 或 SVG 直出高解析度向量圖與 PNG。
- 所有圖形檔案必須鏡像同步至 Google Drive 金庫，並在 `handoff.md` 中記錄 SHA-256 與絕對路徑。

---

## 📜 五、全軍誓約與抗遺忘自我校準 SOP

1. **遇圖必查手冊**：任何 Agent 只要被指派「繪製架構圖、四圖一表、白皮書插圖、簡報封面、影片看板」，強制在動工前讀取本手冊對齊元素。
2. **消滅純文字堆砌**：凡交付成果中僅有冗長文字而缺乏母艦解剖透視者，海關門禁立即判定 `REJECT_DRY_TEXT`，責令退回重畫！
3. **終身傳承**：本規範由最高統帥 Jack Hu 親裁立憲，指揮官小米執筆固化，全軍將士刻石遵守，萬世不移！
