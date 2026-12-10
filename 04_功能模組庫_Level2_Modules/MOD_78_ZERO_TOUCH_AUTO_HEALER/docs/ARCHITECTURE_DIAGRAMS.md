# PG-MOD-78 ARCHITECTURE DIAGRAMS (向量架構圖冊)

## 1. 系統總體拓撲圖 (Mermaid Architecture)

```mermaid
flowchart TB
    subgraph INGRESS["1. 多模態無障礙輸入層"]
        U["📱 使用者 (Margaret)"] -- "搖一搖 + 口語報錯" --> S["🛡️ TelemetryIntentSanitizer"]
        S -- "PII 遮罩 + 意圖分離" --> PAYLOAD["Typed UserIntent Payload"]
    end

    subgraph TRIAGE["2. 檢傷分類與重現層"]
        PAYLOAD --> TR["🚨 TriageReproducer"]
        TR -- "產生 Playwright 腳本" --> MAIN_EXEC["Main Branch Execution"]
        MAIN_EXEC -- "✔ 紅燈確認 (Exit Code != 0)" --> REPRO_CONFIRMED["Reproduction Confirmed"]
    end

    subgraph SURGERY["3. 作用域微創手術層"]
        REPRO_CONFIRMED --> SP["🔪 SurgicalPatcher"]
        SP -- "PG-MOD-77 作用域鎖死 (<= 5 行)" --> PATCH["Surgical Minimal Patch"]
    end

    subgraph VERIFY["4. 平行世界雙軌影子會診"]
        PATCH --> SO["⚖️ SecondOpinionShadow"]
        SO -- "Side-by-Side 雙軌" --> DIFF["UI / API / DB 3層 Diff"]
        MUT["12個預埋突變 Bug"] -- "注入壓測" --> SO
        DIFF -- "12/12 攔截 + 預期吻合" --> CONF["Fix Confidence: 100%"]
    end

    subgraph DEPLOY["5. 帶安全氣囊部署層"]
        CONF --> AD["🚀 AirbagDeployer"]
        AD -- "Gate-Before-Ship 雙簽" --> CR["Cloud Run Staging/Prod"]
        CR -- "冒煙測試" --> SMOKE{"冒煙結果"}
        SMOKE -- "失敗" --> ROLLBACK["0.5s 自動回滾流量 + 電話叩叫"]
        SMOKE -- "成功" --> PROD_LIVE["正式版就緒"]
    end

    subgraph CLOSURE["6. 終端人本閉環驗收"]
        PROD_LIVE --> UC["📱 UserClosureGateway"]
        UC -- "App 推播" --> THUMB["Margaret 領藥確認按 👍"]
        UC -- "Twilio 電話" --> VOICE["ElevenLabs Scribe 核驗 'Yes'"]
        THUMB & VOICE --> CLOSED["🎉 案件正式完封關閉 (USER CLOSED)"]
    end
```
