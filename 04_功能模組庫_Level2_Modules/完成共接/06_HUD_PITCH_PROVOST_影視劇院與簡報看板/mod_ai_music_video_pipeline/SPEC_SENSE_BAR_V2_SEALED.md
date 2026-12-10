# PHANToM Grid :: MOD_AI_MUSIC_VIDEO_PIPELINE (v2.5.0-SEALED)
> **全軍封箱版本**：`v2.5.0-SOVEREIGN-SEALED`  
> **最高統帥**：Jack Hu（霸丸哥）親裁定奪（2026-11-27）  
> **執行官**：全軍掌舵者兼指揮官秘書長小米 (Commander Xiaomi)  
> **狀態**：**【已封箱收合・永久歸檔零遺失・暫停擴充・換下一個全新任務】**

---

## 🏛️ 一、統帥聖諭與封箱原則 (Supreme Sovereign Ruling)

1. **不照單全收（Rule 255 / PG-SKILL-ANTI-BLIND-ACCEPTANCE）**：
   - 拒絕外部 AI（如 OpenCode 空轉循環）產生的虛假擴充、重複代碼膨脹與幻覺部署指令。
   - 堅守五大核心戰略支柱與壓模自舉立憲（Rule 122）：三腦協調與高階算力路由已由底層神兵（PG-MOD-26 雙腦仲裁、PG-MOD-42 三腦融合、PG-MOD-44 零成本路由）統管，嚴禁在 Level 2 業務模組中私造重複空殼輪子。
2. **乾貨全數收合，心法分流固化**：
   - 來自「三師爸 Sense Bar — AI 影片新手課（Ep.1~Ep.4）」的所有硬核實戰心法，已全數提煉入庫，分別銘刻於：
     - **多媒體視效小腦**：[`AGENTS2.md`](../../AGENTS2.md) § 2.5.15 / **Rule 256** (`AI-VIDEO-STORYBOARD-SPATIAL-AUDIO-QA-INVARIANT`)
     - **底層微內核與安全小腦**：[`AGENTS4.md`](../../AGENTS4.md) § 4.5.15 / **Rule 257** (`CLOUD-DRIVE-COMPILATION-ISOLATION-INVARIANT`)
     - **7 吋戰情閉環小腦**：[`AGENTS7.md`](../../AGENTS7.md) § 7.5.15 / **Rule 258** (`SEVEN-INCH-VIEWPORT-HARDWARE-DASHBOARD-TYPOGRAPHY-INVARIANT`)
     - **避坑防禦帳簿**：[`pitfalls.md`](../../pitfalls.md) / **PITFALL-119** (Pitfall 51)
     - **7 吋看板獨立 HTML 模板**：[`templates/hud_7inch_1024x600_template.html`](../../templates/hud_7inch_1024x600_template.html)

---

## 🗺️ 二、七關全流程工程約束地圖 (Seven-Gate Storyboard Matrix)

```
[第一關：劇本分鏡] ──> [第二關：算力首幀] ──> [第三關：空間一致性] ──> [第四關：台味語音] 
        │                                                               │
        └───> [第五關：立體聲混音] ──> [第六關：抽幀質檢審片] ──> [第七關：商用授權閉環]
```

| 關卡 | 關鍵工程參數 | 硬性防禦紅線 | 驗收標準 |
| :--- | :--- | :--- | :--- |
| **01. 劇本分鏡** | 單鏡頭時長 $\le 12.0\text{s}$（建議 $3.5\text{s} \sim 9.5\text{s}$） | 嚴禁 $>12.0\text{s}$，防止模型在 $9\text{s}$ 後擅自切換鏡頭角 | 劇本切片時間戳嚴格單調遞增 |
| **02. 算力首幀** | 首幀去廣告 Prompt（單一光源 + 雙手動作 + 桌面日常雜物） | 強制負向 Prompt：禁止無關標語、去 酒窩/酒窝 (dimple) 免坑洞、臉頰純淨無痣斑 | 算力成本公式：時租單價 $\times$ 秒數 $\div 3600$ |
| **03. 空間一致性** | 4 階段動作錨定法（靜止構圖 $\to$ 微動作起手 $\to$ 主動作展開 $\to$ 收尾定格） | 對話雙人鏡頭強制 180° 軸線（嚴禁越軸）、人物左右固定 | 換衣/背景置換保持臉部特徵一致 |
| **04. 台味語音** | 破音字與專業名詞強行拼音註音鎖定（「星期」、「企業」、「品質」、「角色」） | 拒絕北京腔/捲舌音，一票否決重錄 | 語音模型：Edge-TTS `zh-TW-HsiaoYuNeural` 優先 |
| **05. 立體聲混音** | 人聲主頻 1kHz~4kHz，SFX 搶先 -0.35s ~ -0.80s | 人聲出現時 BGM 強制避讓至 15% 響度（-16dB 衰減） | 四階無痛修音梯（重挑模型 $\to$ 句首插入副詞 $\to$ 音量微調 $\to$ 混音壓制） |
| **06. 抽幀質檢** | 手部近景 6fps 抽幀、場景連貫性 1fps 抽幀、單幀閃爍 (Flicker) 檢測 | 空間偏移或閃爍指數 $>0.30$ 強制施加 1.35x 剛性幾何阻尼衰減 | 物理零穿幫、無突變跳幀 |
| **07. 商用授權** | 三問防禦（商用許可證明？訓練數據是否合法授權？產出版權歸屬誰？） | 嚴禁使用無商用許可模型產出商業影片 | 法律合規性 100% PASS |

---

## 🎨 三、7 吋硬體看板 (1024×600) 監控視覺規範

- **視口解析度**：$1024 \times 600\text{ px}$（16:9 橫向觸控螢幕）。
- **黃金三層網格**：
  - 頂部狀態列：$44\text{px}$（模組 ID、VRAM 實體條、ASIL-D 綠燈標籤）。
  - 中段三欄核心儀表板：$344\text{px}$（左欄七關進度卡、中欄即時抽幀與波形預覽、右欄 4 項門禁與阻尼監控）。
  - 底部日誌滾動帶：$172\text{px}$（單行高 $22\text{px}$，最新日誌自動滾動）。
- **字級階層與防呆**：
  - 主標題 $16\text{px}$ (Bold)、卡片標頭 $12\text{px}$ (SemiBold)、數值 $20\text{px}$ (ExtraBold)、日誌 $11\text{px}$ (Regular)。
  - 強制啟用 `font-variant-numeric: tabular-nums`，秒數跳動零版面抖動。
  - 獨立模板檔案已封裝於：[`templates/hud_7inch_1024x600_template.html`](../../templates/hud_7inch_1024x600_template.html)。

---

## 🛡️ 四、底層硬核門禁與編譯隔離規範 (Infrastructure Gates)

1. **雲端硬碟編譯物理隔離（Rule 257 / PITFALL-119）**：
   - 嚴禁直接在 Google Drive 虛擬硬碟（`G:\`）執行 `cargo build`、`npm install`、`pip install` 或重度檔案寫入，防止 Windows 虛擬檔案系統 I/O 100% 假死鎖死（`os error 5`）。
   - 本地編譯一律轉移至 NVMe 本地磁區（`phantom_ssot_local` 或 `mirror_sandbox`）。
2. **四項生產級黑盒壓測驗證 (All 4 Tasks Passed)**：
   - Task 1: Golden Benchmark & ZDR Canonical Seal Verified (0.00MB 殘留)。
   - Task 2: Chaos Spike Damping Verified (1.35x 剛性阻尼)。
   - Task 3: NaN/Inf Ingress Interception Verified (邊界攔截)。
   - Task 4: 50.0GB VRAM Hard Fuse Verified (ASIL-D 硬熔斷)。

---

## 📦 五、模組封箱目錄與檔案指針

```
04_功能模組庫_Level2_Modules/mod_ai_music_video_pipeline/
├── README.md                      # 模組基礎規格與入門說明
├── task_spec.yaml                 # 任務規範與五大門禁宣告
├── module_kernel.py               # 核心算子狀態機與 50GB VRAM 熔斷
├── pipeline_integration.py        # 管線集成與事件雙流
├── run_test_task.py               # 四大黑盒測試驗證腳本
├── zdr_audit.py                   # 2-Pass ZDR (0.00MB) 與 SHA-256 簽核
└── SPEC_SENSE_BAR_V2_SEALED.md    # [本檔] 全套 Sense Bar 影片新手課全要素密封封箱手冊
```

> 🎖️ **本模組全套資產已完成三向同步（工作樹、本地 SSOT、G 槽母庫），狀態正式封存。全軍準備進入下一個全新作戰任務！**
