---
name: gate-before-ship
description: PHANTOM GRID 全域交付審查技能（Gate-Before-Ship Global Skill）。面對任何官方交付任務與賽事交卷時強制掛載。依據各賽事 match_manifest.yaml 動態宣告之交付清單，按需動態執行專屬測試斷言；未宣告資產自動動態豁免（SKIPPED），宣告資產必須 100% 全綠 PASS 方可核發放行憑證，落實雙簽海關防禦互鎖。
---

# 🛡️ gate-before-ship：PHANTOM GRID 全域交付前動態測試門禁審查技能

> **所屬軍階**：PHANTOM GRID 全軍通用品質管制與海關放行最高技能（Global Gating Skill）  
> **依據憲法**：憲法第 6 條（賽事補件與交卷通知）、第 10 條（全域操作規範）、第 19 條（質檢落款六部曲閉環）、Rule 40（線上Demo部署必測）、Rule 41（動態賽事畫像按需掛載門禁）  
> **首發黃金樣板**：`01_賽事專區/202610_Crypto_Worlds_Fair_Solana_DvP/`  
> **版本**：v1.0 (2026-10-09 指揮所正式頒布立憲)

---

## 📌 何時觸發本技能 (Trigger Conditions)
凡出現以下任一場景，全體 Agent（特助小幫手、二辦、三辦、小米）必須**無條件強制掛載本技能**：
- 「準備交卷」、「提交賽事作品」、「產出最終交付包」
- 「執行交付審查」、「海關放行檢查」、「驗證 match_manifest.yaml」
- 「檢查提交資料夾 01~07 是否合規」、「產生審計回執」
- 任何賽事或產品正式上線前的最終防禦檢驗

---

## 🏛️ 一、 核心哲學：動態賽事畫像按需掛載 (Dynamic Match Profile)

不同賽事的提交表單機制各異：
- **純算法/代碼賽**（如 Kaggle、純智能合約審計）：只需代碼與依賴文件。
- **展示型黑客松**（如 lablab.ai、DoraHacks）：強制要求 2~3 分鐘方案 B 1080P 演示影片。
- **產品展/生態 Showcase**（如 Crypto World's Fair）：重點審查線上 LiveApp、Pitch Deck 簡報、架構企劃與提交文案。

因此，全軍測試門禁採取**「動態賽事畫像按需掛載門禁」**：
1. **宣告驅動 [REQUIRED]**：各賽區根目錄必備 `match_manifest.yaml`，凡宣告為必填或列入交付範圍之項目，100% 執行專屬測試斷言。
2. **非必要動態豁免 [⏭️ SKIPPED]**：賽事未強制要求的資產自動跳過，絕不造成無謂阻擋與格式內耗。
3. **零殘留與無暗礁**：任何已宣告項目出現 1 項失敗即全面熔斷阻斷，禁止交卷！

---

## 📊 二、 官方資產交付：7大資產交付測試門禁判定與強制斷言設定

```text
[PHANTOM GRID // 7大資產交付測試門禁判定設定]
========================================================================================================
資產項目目錄                    專屬測試腳本 / 斷言函式        必須通過的強制判定條件 (Hard Assertions)
--------------------------------------------------------------------------------------------------------
1. 01_專案企劃與架構_Specs      test_specs_audit.py           • assert 具備完整四圖一表 (拓撲/時序/狀態/熔斷)
                                                              • assert 架構圖包含逾時原子回滾路徑 (Atomic Reclaim)
                                                              • assert Markdown 語法無未閉合標籤、無死鏈、無 ANSI 轉碼亂碼
                                                              • assert 包含 ASIL-D 零腦裂與物理銷毀 (ZDR) 安全章節
--------------------------------------------------------------------------------------------------------
2. 02_核心代碼庫_SourceCode     test_source_code.py           • assert 1,500 次極限混沌壓測 100% 通過 (Zero Fault)
                                                              • assert 狀態機滿足 100% 不變量 (Zero Brain-Split Invariants)
                                                              • assert 依賴清單 requirements.txt 精簡且通過安全性弱點掃描
                                                              • assert 核心算子/微內核延遲達標 (< 1.0 ms)
--------------------------------------------------------------------------------------------------------
3. 03_封面圖_CoverImage_16x9    test_cover_image.py           • assert 圖片尺寸 == 1920x1080 (16:9 標準比例)
                                                              • assert 標題無 Text-Overflow (杜絕字被吃掉/衝出框)
                                                              • assert 包含最高統帥 Jack Hu 標註與高對比外鏈
--------------------------------------------------------------------------------------------------------
4. 04_簡報投影片_Slides_PDF     test_slides_pdf_audit.py      • assert 全文無 "ð", "ï" 轉碼亂碼 (P1 徹底杜絕 ANSI 損壞)
                                                              • assert 垂直內容覆蓋率 >= 78% (P3，消滅大片死黑空洞)
                                                              • assert 包含逾時原子回滾路徑 (P8，Atomic Reclaim)
                                                              • assert 封底必須包含實體可掃碼 QR Code 圖像 (P13 實體嵌入)
--------------------------------------------------------------------------------------------------------
5. 05_方案B演示影片_DemoVideo   test_video_1080p_audit.py     • assert 總時長介於 2:15 ~ 2:45 (嚴禁不足 2 分鐘)
                                                              • assert 實機 Live Demo 畫面佔比 > 50%
                                                              • assert 終端視窗四邊閉合 (嚴禁頂部開天窗)
                                                              • assert 底部字幕安全抬升 >= 100px (避開進度條)
                                                              • assert 核心跑分獨立等寬金黃高亮行 (Mono Callout)
--------------------------------------------------------------------------------------------------------
6. 06_線上Demo部署_LiveApp      test_live_app_closure.py      • assert GET /healthz 狀態碼 == 200 OK (探活)
                                                              • assert 前端輸入具備 Token-2022 擴展黑名單紅框阻斷
                                                              • assert 100 批次並發壓測 Pass Rate == 100.0%
--------------------------------------------------------------------------------------------------------
7. 07_官方提交文案_Submission   test_submission_package.py    • assert 全文無 "ð" 等 ANSI 轉碼破壞符號
                                                              • assert Short Pitch 為純單行且長度 <= 280 字元
                                                              • assert Tags 全面採用連字號 (Hyphen) 防空格斷詞
                                                              • assert 包含 -b main 與 3 行極速復現指令
========================================================================================================
```

---

## 🛠️ 三、 執行流程與標準操作 (Standard Operating Procedure)

### 步驟 1：檢驗或產出 `match_manifest.yaml`
於賽事專屬目錄（例如 `01_賽事專區/202610_Crypto_Worlds_Fair_Solana_DvP/match_manifest.yaml`）定義交付畫像：
```yaml
tournament_id: "202610_Crypto_Worlds_Fair_Solana_DvP"
tournament_name: "Crypto World's Fair 2026 - Solana Track"
team_name: "PHANTOM GRID"
commander: "Jack Hu"
required_deliverables:
  - id: "01_Specs"
    dir_name: "01_專案企劃與架構_Specs"
    test_script: "test_specs_audit.py"
    mandatory: true
  - id: "02_SourceCode"
    dir_name: "02_核心代碼庫_SourceCode"
    test_script: "tests/test_solana_dvp_chaos.py"
    mandatory: true
  - id: "03_CoverImage"
    dir_name: "03_封面圖_CoverImage_16x9"
    test_script: "test_cover_image.py"
    mandatory: false
  - id: "04_Slides_PDF"
    dir_name: "04_簡報投影片_Slides_PDF"
    test_script: "render_pdf.py"
    mandatory: true
  - id: "05_DemoVideo"
    dir_name: "05_方案B演示影片_DemoVideo_1080P"
    test_script: "test_video_1080p_audit.py"
    mandatory: false
  - id: "06_LiveApp"
    dir_name: "06_線上Demo部署_LiveApp"
    test_script: "test_live_app_closure.py"
    mandatory: true
  - id: "07_SubmissionPackage"
    dir_name: "07_官方提交文案_SubmissionPackage"
    test_script: "test_submission_package.py"
    mandatory: true
```

### 步驟 2：調用全域審查驅動器 `audit_match_deliverables.py`
執行命令：
```bash
python audit_match_deliverables.py --manifest "G:\我的雲端硬碟\260803_opencode\01_賽事專區\202610_Crypto_Worlds_Fair_Solana_DvP\match_manifest.yaml"
```

### 步驟 3：輸出標準雙簽審計回執 (Audit Receipt)
回執範本標準：
```text
====================================================================================================
🛡️ PHANTOM GRID // 動態交付門禁全域審查成果 (GATE-BEFORE-SHIP RECEIPT)
====================================================================================================
賽事識別：202610_Crypto_Worlds_Fair_Solana_DvP
戰隊名稱：PHANTOM GRID (Commander: Jack Hu)
審查時間：2026-10-09T08:15:00+08:00

[檢驗成果清單]
- [01_Specs] 專案企劃與架構：[✅ PASS] (四圖一表、DvP 架構白皮書合規)
- [02_SourceCode] 核心代碼庫：[✅ PASS] (1,500 次混沌壓測 100% 零腦裂)
- [03_CoverImage] 封面圖：[⏭️ SKIPPED] (賽事表單未要求，動態豁免)
- [04_Slides_PDF] 簡報投影片：[✅ PASS] (1.72MB 高密度滿版、代碼窗與拓撲圖)
- [05_DemoVideo] 方案B演示影片：[⏭️ SKIPPED] (純線上展會豁免)
- [06_LiveApp] 線上Demo部署：[✅ PASS] (15/15 全綠、探活 200、Token-2022 防呆)
- [07_SubmissionPackage] 官方提交文案：[✅ PASS] (7/7 全綠、零亂碼、複製直通)

門禁判定：🌟 100% ALL GATED CHECKS PASSED (放行簽證生效)
====================================================================================================
```

---

## 🔒 四、 雙簽海關防禦互鎖機制 (Triple-Lock Protocol)
1. **👑 小幫手（特助工兵）**：負責工程代碼實裝、單元測試、輸出全項測試報告回執與測試日誌。
2. **👩‍💼 秘書長小米（海關關長）**：依據 `match_manifest.yaml` 逐項校對，核發 `[CLEARANCE_GRANTED]` 放行簽證。
3. **🎖️ 哥（霸丸總指揮官）**：親自審閱最終交付清單，簽發發布大印（`RELEASE_SEAL.json`），一鍵點火提交！

---

## 🧬 五、 全域自學抗體庫（反脆弱經驗固化）
凡遇到以下歷史暗礁，門禁腳本必須自動攔截：
1. **文字截斷防禦**：等寬字級自適應計算，右側強制保留 180px 安全邊距。
2. **亂碼地毯式清洗**：禁止出現 `ðŸ`、`â€` 等 Windows-1252 損壞字元，提交文案 100% 純淨 ASCII/UTF-8。
3. **大字廣播級排版**：投影片正文 >= 26px，主標 >= 64px，核心跑分獨立琥珀金 Callout。
4. **鏈上逾時回滾分支**：DvP 流程圖必須明確繪製紅橘色虛線「Timeout Atomic Reclaim」原路退款分支，展現零資金鎖死架構。
5. **Token-2022 擴展黑白名單防呆**：前端硬性阻斷 Transfer Fee 與 Non-Transferable 代幣，狀態機回報 ASIL-D 安全阻斷。
