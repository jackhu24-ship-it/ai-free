# PG-MOD-78 SPEC-FIRST TECHNICAL WHITE PAPER
## 系統規格說明書 (四圖一表架構白皮書)

### 一、 系統總體拓撲圖 (System Topology)
```text
[終端受害者 (Margaret)] ──(搖一搖 + 語音投訴)──> [意圖脫敏器 (Intent Sanitizer)]
                                                          │ (PII Masking & Intent Schema)
                                                          ▼
                                            [檢傷復現器 (Triage Reproducer)]
                                                          │ (Playwright E2E 腳本)
                                                          ▼
                                            [main 分支紅燈斷言 (Red Light Verified)]
                                                          │
                                                          ▼
                                            [微創手術刀 (Surgical Patcher)]
                                                          │ (<= 5 行單行修復: += 改 -=)
                                                          ▼
[12 混沌突變陷阱] ──(注入)──> [影子雙軌會診器 (Second Opinion)] <── (main vs fix 雙容器)
                                      │
                                      ▼ (12/12 攔截 + 3層 Diff 比對 + 100% 信心)
                                [帶氣囊部署器 (Airbag Deployer)]
                                      │
                         ┌────────────┴────────────┐
                         ▼ (冒煙失敗)               ▼ (冒煙成功)
                  [0.5s 自動回滾]             [使用者驗收閘道 (User Closure)]
                  [電話叩叫工程師]             (App按讚 👍 / Twilio 語音回答 'Yes')
```

### 二、 四階段時序流轉圖 (Timing Flow)
1. **T0 ~ T+120s**：Telemetry Ingest ➔ PII Strip ➔ Intent Extraction ➔ Playwright Test Generated.
2. **T+120s ~ T+300s**：Run Test on `main` (RED LIGHT PASS) ➔ PG-MOD-77 Scoped Surgery ➔ Minimal Patch Created.
3. **T+300s ~ T+700s**：Parallel Shadow Run (main vs fix) ➔ UI / API / DB Diff ➔ 12 Mutation Tests Injected (12/12 Intercepted) ➔ Confidence = 1.0.
4. **T+700s ~ T+1114s**：Auto Merge ➔ CI/CD Build ➔ Cloud Run Deploy ➔ Smoke Test PASS ➔ Twilio Outbound / In-App Confirmation ➔ Closed.

### 三、 狀態機生命週期圖 (State Machine Lifecycle)
```text
IDLE ➔ INGESTING ➔ TRIAGE_RED_VERIFIED ➔ SURGERY_PATCHED ➔ SECOND_OPINION_APPROVED ➔ AIRBAG_DEPLOYED ➔ USER_CLOSURE_PENDING ➔ CLOSED
                 │ (未復現紅燈)           │ (信心 < 1.0)              │ (冒煙失敗)          │ (使用者猶豫)
                 ▼                      ▼                          ▼                    ▼
             REJECTED              BACK_TO_SURGERY             ROLLBACK_ALERT        BACK_TO_SURGERY
```

### 四、 安全防護硬熔斷門禁圖 (Safety Fuse & Airbag Gate)
- **Gate 1 (Prompt Injection Fuse)**: Any user utterance containing bypass keywords is strictly cast to `data`, never code.
- **Gate 2 (PII Shield)**: Regex patterns (`\b\d{3}-\d{2}-\d{4}\b`, patient names) replaced with `[REDACTED]`.
- **Gate 3 (Test-the-Tester Guard)**: Verifier must intercept 12/12 poisoned MRs.
- **Gate 4 (Airbag Deployment)**: Automated Cloud Run traffic shifting with 0-second rollback fallback.
- **Gate 5 (Human Edge Authority)**: System closure requires cryptographically signed or definitive STT `Yes`.

### 五、 全鏈路資料合約算子對齊表 (Data Contract Table)
| 欄位 / 參數 | 形態 (Type) | 物理邊界 / 驗證約束 | 說明 |
| :--- | :--- | :--- | :--- |
| `incident_id` | `String` | `^INC-[A-F0-9]{8}$` | 事件唯一追蹤碼 |
| `user_intent` | `Enum` | `[MED_REFILL_ERROR, UI_GLITCH, GENERAL_BUG]` | 嚴格受控意圖列舉 |
| `raw_telemetry` | `Dict` | Sanitized (0% PII) | 點擊錄像與裝置診斷包 |
| `triage_script` | `String` | Playwright Python / PyTest | 必須在 main 產生 exit code != 0 |
| `patch_diff` | `String` | $\le 5$ lines, zero multi-file | 單行微創修復補丁 |
| `diff_layers` | `Struct` | `{ui_diff: 0, api_diff: 1, db_diff: 1}` | 3層影子比對狀態結果 |
| `confidence` | `Float` | `confidence == 1.0` | 100% 第二意見信心評分 |
| `user_approval`| `Enum` | `[THUMBS_UP, VOICE_YES, REJECTED]` | 終端受害者驗收結果 |
| `zdr_leak_mb` | `Float` | `zdr_leak_mb == 0.00` | 3-Pass 物理清零殘留量 |
