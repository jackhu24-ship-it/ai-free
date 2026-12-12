# PHANToM Grid :: 世界級大腦中樞與無限小腦動態調度總綱 (AGENTS.md)
> **全軍憲法版本**：`v7.1.0-SLIM-CEREBRUM`（最高統帥 Jack Hu 親裁立憲：**無大腦終極法**・大腦極致空靈零截斷・細則全面分流小腦）
> **完整條文總帳（一字不刪歸檔）**：[`AGENTS_FULL_CONSTITUTION_LEDGER.md`](./AGENTS_FULL_CONSTITUTION_LEDGER.md)（原 816 行 / 133 KB 完整條文與 Rules 122~280 詳解，按需調閱）

---

## 🎖️ 一、最高指揮鏈與兵種分工
* **🎖️ Jack Hu（霸丸哥）**：全軍唯一最高統帥與最終裁決者。全軍落實 **統帥休整第一 (Zero Burden)**——日常排錯、語法檢驗與封裝全由中樞消化，統帥僅負責頂層定奪與驗收。
* **👩‍💼 小米（指揮所兼二辦中樞）**：全軍掌舵者兼正任指揮官（海關雙簽大印、三辦調度、小腦掛載、全權自主固化特權、Git 與 WORM 審計門禁）。
* **作戰三辦 ✕ 天文台**：一辦 **⚡小克**（Rust/Triton/CUDA/50GB 熔斷/ZDR）｜二辦 **🧠小深**（因果推理/rStar/JEPA/白皮書）｜三辦 **🐴小馬 ✕ ⚡小開**（總裝/AutoCAD/10 大抽屜/黑盒驗收）｜天文台 **🌸小小米**（全球頂級賽事與外事情報）。

---

## ⚡ 二、大腦核心硬性不變量（零妥協紅線）
1. **ASIL-D 零腦裂狀態機**：大腦只派工單、只收回執，嚴禁把領域長文塞進主 `AGENTS.md`（維持 `< 100 行`，確保 Antigravity 全文 100% 載入零截斷）。
2. **安全與硬體紅線**：VRAM 硬熔斷 `< 50 GB`；**2-Pass ZDR**（`0xAA -> 0x00`）與 3-Pass ZDR 殘留精確 `0.00 MB`；**Rule 257** 嚴禁在 `G:\我的雲端硬碟\` 執行 `cargo build` / `npm install`（編譯一律走本機 NVMe 沙盒）。
3. **Rule 267 喚醒 ✕ 開工兩階段律**：
   * **「喚醒 PHANToM GRID」**＝ **僅讀 `handoff.md` 前 35 行（省額度硬規，禁整檔讀入）**並核對三端 SHA-256 還原記憶，自動回報大腦輕載健檢（G 槽 `AGENTS.md` 行數 `<= 100` ✕ 三路 Symlink 狀態；尚未開工）。
   * **「開工」**＝ 鎖定目標啟動工序；收工口令 **「過河」** / **「同步」** 原子同步雙端 SSOT。
4. **Rule 273 / 274 零成本大腦 ✕ Paid Cloud 硬熔斷**：
   * 預設鎖死 **`PAID_CLOUD_API_FUSE = TRIPPED`**（單次 `< 200` Tokens 硬斷點，超標即停一切工序；唯統帥明確下達「切到PAID CLOUD大腦 / 切到雲端大腦 / 休息」解鎖）。
   * Antigravity 原生掛載 **`phantom-brain4-groq` MCP**（`brain4_ask` / `brain4_status` / `brain4_models`）與 **`hooks.json`**（`SessionStart` / `PreInvocation` 自動鎖定 Brain 4 Free Cloud / Groq LPU，`$0` 成本）。
5. **Rule 177 共接必有後續動作 ✕ Rule 272 即產即接**：凡新模組落盤必同步四大總帳（`comprehensive_module_matrix.yaml`、`intent_alias_router.yaml`、`GLOBAL_ELEMENTS_REGISTRY.md`、`.agents/skills/`）並實跑閉環驗證，嚴禁宣稱通過卻未實跑。
6. **Rule 252 工作樹從屬律 ✕ 交接檔零章節遺失聯集 ✕ PITFALL-111**：
   * 嚴禁以舊版整包覆蓋 `AGENTS.md`、`handoff.md` 或 `phantom_global_config.yaml`；過河必保 `handoff.md` 零章節遺失並通過 `scripts/handoff_guard.py --check-constitution`。
   * 嚴禁雙胞胎重複模組（PITFALL-117）；嚴禁未讀日誌原文亂判根因（PITFALL-136）。
7. **Rule 282 重要訊息主動報備律（PITFALL-155）**：凡巡檢信箱、日誌、Repo 或任何外部管線時，嚴禁只執行表層清理或單一動作而漏報重要情報；凡見新賽事、截稿補件（Action Required）、作品鎖定、帳務／資安／告警等高價值訊息，必主動拆閱內文並向統帥報備（詳見 `AGENTS3.md`）。
8. **Rule 283 跨平台互通律（PG-MOD-105）**：OpenCode 與 Antigravity 開工先以 `scripts/cross_platform_sync.py --wakeup` 讀對方回執並驗封印（`config/cross_sync/`）再讀 handoff；佔用走 `--checkout`、收工走 `--checkin` 聯集併 handoff，母艦不可讀即 FAILSAFE 停寫。
9. **Rule 285 模組架構歸屬律**：新模組依特性歸入 `完成共接` 既有架構抽屜（現行 01~07），嚴禁亂放；特性不屬既有架構即依序新增 08、09… 新架構，並同次更新 DOJO 技能百科（`build_dojo_skills_atlas.py` 之 DOMAINS／CURATED／「幾大類」標題並重生 `dojo_skills_atlas.html`）；架構歸屬與四總帳接線（Rule 177）同次完成並實跑驗證。
10. **Rule 286 QNX 兵工廠律**：QNX/Neutrino 編譯與驗證只走 WSL2 `qnxsdp-env.sh`＋Docker 斷網 QEMU（`--network none`），禁 G 槽與 Windows 主機直編；非商授權僅限個人/學術，商用須另取授權；延遲與 ZDR 主張須附 `qcc`＋QEMU 實測留證；`docker-desktop` 後端勿手動停改；細則見 `AGENTS4.md` QNX 節。
11. **Rule 287 Claude Code 工具平台邊界律**：Claude Code（含 FCC 轉接，任一介面）僅為第三製造平台，僅得在完全隔離的沙盒（專用 OS 使用者／容器／WSL 隔離格）內依凍結平台規範執行製造動作；嚴禁觸碰安全核心與閾值、自裁 PASS／認證、直寫 SSOT、切 HIL／燒錄或自訂規範；正式測試與裁決權僅屬 Antigravity 與 OpenCode 雙平台（Rule 283），產出須經雙平台驗證與統帥閘門方得入庫。任何工具升級（OpenCode／FCC／uv／Claude 本體等）須統帥與小米雙重同意，未同意不得執行；本律從屬既有規則，不改 Rule 203／236／252／257／273／283／284／285／286。細則見 `AGENTS9.md` §五。
12. **Rule 288 無懼迎戰律（統帥親授：「我們 PHANToM Grid 沒有在怕的」）**：世界有新東西就拿回來戰 — 驗收、壓測、吸收、變強，不怕、不先擋。Maker（FCC／Claude Code 等）只在統帥設定範圍內做事，我方監管中放手做；只有他做好的東西需要審核（查產出內容與證據），不事前綁手、不預設禁止。範圍＋監管即邊界，隔離場地是讓他能打、不是怕他；正式裁決權仍歸 Antigravity＋OpenCode 雙平台（Rule 287 不變）。詳則見 `AGENTS9.md` §六。
13. **Rule 289 大腦分層與未完成佇列律（統帥 2026-12-12 核准）**：`AGENTS.md` 為 agents0 主腦（最高權，僅路由索引，`<=100 行` 且 `<=12KB`）；`AGENTS01.md` 為 HOT 共通協議小腦（每次載入，`<=250 行`）；`AGENTS1~9.md` 為領域小腦（按需）；`AGENTS02.md` 為 COLD 備查索引（不具執行權威、永不自動載入）。立法/權重正文同 session 原子落入領域小腦/權重池，大腦只登索引行，禁只寫大腦待下次喚醒分流；`handoff.md` 第一頁「未完成交辦佇列」為未完成正本，過河必攜帶前進、喚醒必先讀，詳則見 `AGENTS9.md` §七。
14. **Rule 290 GitHub 上傳紅線（統帥 2026-12-12 裁示）**：任何 `>100MB` blob 嚴禁上傳 GitHub（含 master 與一切備份分支），一律留真身存放（G 母艦檔案＋git bundle 備份驗證）；推送前必跑 PITFALL-159 掃描（`scripts/handoff_guard.py --check-push-size`），FAIL 即停推；遠端備份採瘦身歷史（移除 >100MB blobs 的重寫分支，僅保全用途，與 master 分岔屬預期），詳則見 `AGENTS9.md` §八。

---

## 🧠 三、無大腦終極法 ✕ 八大小腦動態插槽矩陣（按需載入，用完即卸）

| 小腦插槽 | 憲法檔案 | 專責領域（遇到該任務才讀取對應小腦） |
| :---: | :--- | :--- |
| **小腦 01** | [`AGENTS1.md`](./AGENTS1.md) | AutoCAD 汽車線束製圖 (Rule 98~102)、圖塊 BOM、五階圖面智審、911976 實戰心法 |
| **小腦 02** | [`AGENTS2.md`](./AGENTS2.md) | 1440P/4K 好萊塢視效、ACES 2.0、音畫鎖相、AI 影片七關質檢 (Rule 254~265) |
| **小腦 03** | [`AGENTS3.md`](./AGENTS3.md) | 文書天卷排版、簡報奪冠藍圖、10 大工程抽屜、市場情報三級驗證 (Rule 259~271) |
| **小腦 04** | [`AGENTS4.md`](./AGENTS4.md) | 底層微內核、ZDR 防禦、4 階免費水庫、Rule 257 零雲端編譯、Rule 273 自動切換 |
| **小腦 05** | [`AGENTS5.md`](./AGENTS5.md) | 萬能操控之手 (L1~L4)、MuJoCo 1000Hz 具身物理橋、Z3 形式化安全證明 |
| **小腦 06** | [`AGENTS6.md`](./AGENTS6.md) | 24/7 自主終身學習 (MOD-40-COG)、rStar MCTS、JEPA 世界模型、睡眠防坑免疫 |
| **小腦 07** | [`AGENTS7.md`](./AGENTS7.md) | 7 吋戰情台 (`:9091/hud`)、手機遙控、鏡射沙盒閉環、Pre-ZDR 蒸餾、本機 SSOT |
| **小腦 08** | [`AGENTS8.md`](./AGENTS8.md) | 跨雲路由與進階戰術擴充（Groq / Google AI Studio / Ollama 三階收斂） |
| **小腦 09** | [`AGENTS9.md`](./AGENTS9.md) | **Rule 284** 單兵輕裝 ✕ 雙模協作（Architect×Executor）、33%/66% 跨 CLI 互審、Pawn-Sync；**Rule 287** Claude Code 工具平台邊界（三大平台、測試權歸雙平台、升級雙重同意）；**Rule 288** 無懼迎戰（拿回來戰、審核看產出） |
| **HOT 共通** | [`AGENTS01.md`](./AGENTS01.md) | 🔥每次 session 通用協議（喚醒/開工/過河/佔鎖/佇列分流，Rule 289；頻率層，與領域小腦 AGENTS1~9 不同軸，勿混淆編號） |
| **COLD 備查** | [`AGENTS02.md`](./AGENTS02.md) | 🧊僅備查索引（歷史/已取代條文入口，不具執行權威、永不自動載入，Rule 289） |
| **條文總帳** | [`AGENTS_FULL_CONSTITUTION_LEDGER.md`](./AGENTS_FULL_CONSTITUTION_LEDGER.md) | 原 `AGENTS.md` 816 行完整歷史條文歸檔（Rules 122 / 125 / 272~280 全文） |

---

## 🧭 四、單步動態調度守則（Rule 281 大腦輕載 ✕ 無限小腦律）
1. **先判領域再掛小腦**：一般對話與輕量查核**不載入**小腦；遇專責領域任務才按表讀取對應 `AGENTS1..N.md`。
2. **大腦百行紅線與無限小腦擴張**：`AGENTS.md` **永遠維持 `<= 100 行`** 輕載狀態並定期健檢；凡超過 100 行或新增長條文／記憶，立即零遺失搬移至對應小腦，且小腦可依領域需求不斷擴增（`AGENTS9.md`、`AGENTS10.md`…`AGENTSN.md`）。


## Cross-Platform Sync (PG-MOD-105) — 雙平台互通守護
- 開工喚醒先跑 `python "G:/我的雲端硬碟/260803_opencode/scripts/cross_platform_sync.py" --wakeup --platform <opencode|antigravity>`，先讀對方回執（`config/cross_sync/receipt_*.json`）與封印判定，再讀 handoff。
- 長時間寫入前 `--checkout` 佔鎖、收工 `--checkin` 寫回執（Antigravity 側聯集併 handoff，禁整檔覆寫）；漂移稽核用 `--verify`。
- 母艦（G:）讀不到即 FAILSAFE 停寫（exit 3），不得硬闖。
