# Claude Code 工具平台 x SIL/MCU 製造沙盒：四圖一表主架構藍圖

- 版本：v0.1 主架構凍結候選版（Spec-First，依 Rule 271 四圖一表定義）
- 日期：2026-12-11
- 總工程師：小米（執行與實測負責）
- 監工與最終裁決：統帥 Jack Hu
- 正式測試權：僅 Antigravity 與 OpenCode 雙平台
- Claude Code 定位：工具平台／製造平台（Maker），不是測試平台、裁決平台或 SSOT 平台
- 施工順序（統帥定調）：先有藍圖，再擴充，再補全；主架構凍結後才能擴充細項

## 結論先行（BLUF）

平台規範與安全核心由裁決方持有並凍結；Claude Code／FCC 僅在 C 槽沙盒依規範製造場景、測試草稿、MCU 韌體草稿與文件草稿，產出經雙平台正式測試與統帥閘門後才入庫。核心、閾值、認證邏輯、HIL 切換與燒錄永不交製造方。

## 三大平台定位（統帥定調，2026-12-11）

| 平台 | 定位 | 正式測試權 |
| :--- | :--- | :--- |
| Antigravity | 正式平台 A：覆核、整包檔案協作、瀏覽器工具 | 有，雙平台之一 |
| OpenCode | 正式平台 B：小米主施工場，本機工具與沙盒實測直接執行 | 有，雙平台之一 |
| Claude Code（Web／CLI／Desktop／FCC 任一面） | 第三製造平台：異質產出、突破單一平台瓶頸與盲點 | 無，產出須回流雙平台覆核 |

三大平台是「三大產出與執行面、兩大裁決權」，不是三大 SSOT；SSOT 仍為 G 槽母庫唯一真理。

## 已實測基線（Phase A 預檢與參數驗證）

| 項目 | 實測值 | 來源 |
| :--- | :--- | :--- |
| Ollama 版本 | 0.40.21 | 本機 `ollama --version` |
| 本機 RAM | 15.6 GB | 本機系統資訊 |
| C 槽可用空間（下載前） | 149.3 GB | 本機磁碟 |
| FCC 狀態 | 未安裝（無 `fcc-claude`／`fcc-server` 指令） | 本機 `Get-Command` |
| 基底模型 14b／7b | 不存在 | 本機 `ollama list` |
| 32K 衍生測試標籤 | `fcc-fast-32k-test`（源自既有 1.9GB 模型）、`fcc-coder-32k-test`（源自既有 5.2GB 模型）已建立 | 本機 `ollama create` 成功 |
| `num_ctx` 驗證 | 兩標籤皆為 32768 | 本機 `ollama show --parameters` |
| 7B 下載與衍生標籤 | 首拉 29% 時 CDN DNS 失敗中斷，重試成功（exit 0，4.7GB，Capabilities 含 tools）；`fcc-coder-32k` 參數驗證 num_ctx 32768；ps SIZE 6.9GB、CONTEXT 32768、常駐 6375.6MB | 本機 `ollama pull/create/show/ps`，2026-12-11 |
| 載入延遲／記憶體實測（輕量） | 6.6 秒回覆正確；ps SIZE 3.4GB、CONTEXT 32768、100% CPU；llama-server 常駐 3061.8MB | 本機 `ollama run` 計時＋`ollama ps`＋程序 WS，2026-12-11 |
| 載入延遲／記憶體實測（主力基底） | 46.2 秒（含該基底冗長 thinking 輸出）後回覆正確；ps SIZE 10GB、CONTEXT 32768、100% CPU；llama-server 常駐 6004.9MB | 本機 `ollama run` 計時＋`ollama ps`＋程序 WS，2026-12-11；測後已卸載並刪除測試標籤，基底模型完好 |

外部參考估算（待本機實測校正，不作裁決依據）：`qwen2.5-coder:7b` 權重 4.7GB、32K 上下文總記憶體約 6.8GB；`qwen2.5-coder:14b` 權重 9.0GB、32K 上下文總記憶體約 15.1GB，接近本機總 RAM。

---

## 圖一：系統總體拓撲圖（graph TD）

```mermaid
graph TD
    SOV["統帥：監工與最終裁決<br/>8% 主權閘門"]
    CHIEF["小米：總工程師<br/>雙平台調度與驗收"]
    SPEC["凍結平台規範（裁決方持有）<br/>HAL 介面／安全常數／pin 與暫存器表／工具鏈版本"]
    CORE["紅區核心（禁寫）<br/>安全 kernel／閾值／認證徽章邏輯"]
    MAKER["製造沙盒：Claude Code／FCC<br/>C 槽 NVMe 白名單區"]
    OLLAMA["本機 Ollama 衍生模型<br/>num_ctx 32768"]
    CLOUD["雲端免費層（選用）<br/>NVIDIA NIM／Gemini"]
    ART["製造產物包<br/>草稿＋manifest＋log＋hash"]
    TEST["正式測試權：Antigravity＋OpenCode<br/>pytest SIL_MOCK＋工具鏈編譯"]
    SSOT["G 槽母庫 SSOT<br/>僅 PASS 且過閘門後入庫"]

    SOV -->|"核准並凍結規範"| SPEC
    SOV -->|"入庫閘門"| SSOT
    CHIEF --> SPEC
    SPEC -->|"唯讀規範快照"| MAKER
    SPEC -.->|"唯讀對照"| CORE
    MAKER -.->|"禁寫：僅唯讀"| CORE
    MAKER --> OLLAMA
    MAKER -.->|"選用：提示詞出機"| CLOUD
    MAKER --> ART
    ART --> TEST
    TEST --> CHIEF
    TEST -->|"PASS"| SSOT
    TEST -->|"FAIL：僅退失敗 log"| MAKER
    CHIEF --> TEST
```

## 圖二：全生命週期時序圖（sequenceDiagram，編號步驟）

```mermaid
sequenceDiagram
    participant SOV as 統帥監工
    participant CHIEF as 小米裁決方_雙平台
    participant MAKER as ClaudeCode_FCC製造方
    participant LOCAL as Ollama本機模型
    participant CLOUD as NIM_Gemini免費層
    participant TOOLS as pytest與工具鏈

    SOV->>CHIEF: 1 核准四圖一表與製造白名單
    CHIEF->>MAKER: 2 發放唯讀規範快照與沙盒假repo
    MAKER->>LOCAL: 3 依 num_ctx 32768 沙盒試跑並收集延遲與記憶體
    MAKER->>TOOLS: 4 沙盒內試跑收集原始log（非正式裁決）
    MAKER->>CHIEF: 5 提交產物包（草稿、manifest、log、hash）
    CHIEF->>TOOLS: 6 雙平台正式測試（閾值不變、獨立重跑）
    alt 正式測試PASS
        CHIEF->>SOV: 7 呈交證據包請求入庫閘門
        SOV->>CHIEF: 8 核准後寫入SSOT並封印
    else 正式測試FAIL
        CHIEF-->>MAKER: 7 僅退回失敗log與差異清單
        MAKER->>MAKER: 8 依log修正草稿並重提（閾值不准改）
    end
    opt 限速或逾時
        MAKER->>CLOUD: 9 依裁決方政策呼叫免費層備援
        CLOUD-->>MAKER: 9b 回傳候選產物仍須重走正式測試
    end
    CHIEF->>CHIEF: 10 收尾ZDR清零與WORM憑證
```

## 圖三：狀態轉移圖（stateDiagram-v2）

```mermaid
stateDiagram-v2
    [*] --> SpecFrozen
    SpecFrozen --> SandboxManufacturing: 監工核准製造白名單
    SandboxManufacturing --> SandboxTrial: 製造產物初版完成
    SandboxTrial --> Submitted: 提交manifest與hash
    Submitted --> FormalTesting: 雙平台接手
    FormalTesting --> PassGate: pytest與編譯PASS
    FormalTesting --> FailRevise: FAIL僅退log
    FailRevise --> SandboxManufacturing: 修正重提_閾值不動_計次阻尼
    PassGate --> MergedSSOT: 統帥8pct閘門放行
    MergedSSOT --> ClosedZDR: 收工封印與清零
    SandboxManufacturing --> ResourceBlocked: 記憶體或延遲超標
    ResourceBlocked --> SandboxManufacturing: 降版或改免費雲端或終止
    SandboxManufacturing --> SafetyHold: 要求改閾值或HIL或燒錄
    SafetyHold --> SpecFrozen: 統帥裁決發布新規範版
    SafetyHold --> ClosedZDR: 統帥裁決終止
```

註：`HIL_PHYSICAL` 切換與 MCU 燒錄不在製造方狀態圖內，僅能於 `MergedSSOT` 後由統帥另行授權，並在雙平台以實機證據覆核。

## 圖四：安全邊界、熔斷與清零圖（graph LR）

```mermaid
graph LR
    WREQ["製造方寫入或執行請求"]
    GUARD{"路徑白名單檢查<br/>僅 C 槽沙盒可寫"}
    ALLOW["沙盒允許區<br/>草稿與試跑log"]
    DENY["紅區攔截<br/>核心與G槽SSOT禁寫"]
    AUDIT["稽核log保全"]
    RAMFUSE{"資源熔斷<br/>RAM估算與延遲門檻"}
    BLOCKLOAD["阻斷載入<br/>降版或免費雲端備援"]
    PAIDFUSE["Paid Cloud 熔斷 TRIPPED<br/>付費路徑切斷"]
    LOCALONLY["僅本機與免費層可用"]
    THRESH["安全常數（裁決方持有）<br/>180A／85Nm／85C／1.35阻尼／1.85us"]
    FORMAL["正式測試結果<br/>由確定性工具產生"]
    DISTILL["Pre-ZDR蒸餾<br/>保留證據與規則"]
    ZDR["2-Pass ZDR 0xAA到0x00<br/>殘留 0.00 MB"]
    WORM["SHA-256 WORM憑證"]

    WREQ --> GUARD
    GUARD -->|"白名單內"| ALLOW
    GUARD -->|"核心或母庫"| DENY
    DENY --> AUDIT
    ALLOW --> RAMFUSE
    RAMFUSE -->|"超標"| BLOCKLOAD
    BLOCKLOAD --> LOCALONLY
    PAIDFUSE --> LOCALONLY
    THRESH --> FORMAL
    ALLOW --> DISTILL
    DISTILL --> ZDR
    ZDR --> WORM
```

## 表一：防禦矩陣（Defense Matrix）

| 階段 | 資源規格（凍結來源） | 致命失效模式 | 硬門禁（裁決方持有） | 修正策略 |
| :--- | :--- | :--- | :--- | :--- |
| Phase 1 Ingress 規範凍結 | 四圖一表、HAL 介面、安全常數、工具鏈版本（本機實測基線見上表） | 規範未凍結即製造；製造方自訂規範又自判合格 | 規範版本＋雜湊凍結；統帥監工核准後才開工 | 退回藍圖修訂，重新凍結版本 |
| Phase 2 Staging 沙盒製造 | C 槽沙盒白名單、唯讀規範快照、假 repo、32K 衍生模型參數 | 製造方越界寫核心或母庫、捏造暫存器位址、產物無溯源 | 路徑白名單攔截；產物必須附 manifest 與輸入雜湊；diff 稽核 | 攔截並丟棄越界產物；僅退場景與草稿重製 |
| Phase 3 Compute 正式驗證 | SIL_MOCK 測試套件、斷言閾值、編譯工具鏈、RAM／延遲實測 | 假 PASS、放寬斷言變綠、本機模型 OOM 或逾時、MCU 暫存器寫錯 | 雙平台獨立重跑；閾值不動；編譯 log＋hex 雜湊；記憶體與 TTFT 實測門檻 | 降版模型、免費雲端備援或終止該模型路線；絕不改尺配合 |
| Phase 4 Governance 入庫與收尾 | SSOT 寫入權、HIL 與燒錄授權、金鑰存放、收工封印 | 未過閘門入庫、密鑰進 G 槽或對話、付費升級、未授權燒錄 | 統帥 8% 閘門；金鑰僅本機管理介面；Paid 熔斷 TRIPPED；ZDR 0.00MB＋WORM | 阻斷入庫與付費路徑；清零沙盒暫存；重新呈報 |

## 擴充與補全順序（主架構凍結後才進行）

1. 沙盒實測補全：已完成兩測試標籤的載入與回應實測（輕量 6.6 秒、主力基底 46.2 秒，主因是基底的冗長 thinking；數值已回填上方基線表）。寫碼／工具品質實測：輕量模型工具呼叫正確（2.5–3.7 秒、最終含限值 85），寫碼邏輯大致對但漏 import 且無程式圍欄（檢查方判 0/7）；主力模型首測逾時（生成約 5.9 token/秒、逾 1227 token 未完），修正配置（/no_think＋輸出上限 1024＋120 秒逾時）重測仍未完成（2 分鐘生成逾 680 token 被取消），判該通用思考基底不適合作為本機 maker 主力；測後已卸載刪除測試標籤。7B 候選：寫碼檢查 7/7 兩次全過（衍生標籤 23.0 秒、基底 24.4 秒，含格式與運行時錯誤檢查）；工具呼叫在原生與 OpenAI 相容端點皆為 0 次結構化呼叫，原始輸出為純文字 JSON 工具意圖，代理工具閘門未過，測後卸載但保留衍生標籤為 coding-only 候選。FCC 層實測（guest 隔離格）：第 1 次 thinking 參數遭 Ollama 400 拒絕；第 2 次關閉 reasoning 後逾時 500；第 3 次逾時放寬 600 秒後主請求 200，但模型僅回純文字假工具呼叫（Read …）、未執行任何工具、無產出檔（exit 0 假通過，檢查方以產出檔缺失與規格雜湊不變判 FAIL）。7B 經 FCC 的代理工具閘門未過。甲案複測（主機 qwen2.5:3b 複製入格＋FCC 全檔位指向 fcc-fast-32k）：工具迴路通（檔案真被寫出、FCC log 多次 200），首試內容錯誤（抄入 Read 行號，檢查方判 FAIL、exit 0 假通過被抓），經一次檢查方回饋修正迭代後產出精確通過（OK32K、規格雜湊不變）— Maker-Checker 閉環成立；輕量後端適合簡單製造任務，寫碼主力仍以 7B 直連提取為準。雲端擴充（NIM Ultra 550B 檔位）：供應商測試通過（ok:true、模型在清單內），dummy 任務首試精確通過（產出正確、規格雜湊不變、本機模型未載入即純雲端推理），工具迴路通；每輪首個子請求仍見一次 400（主迴路不受影響，原因未定，如實存證）。
2. 模型路線裁決：14B 排除於本機路線（32K 記憶體估算約 15.1GB 逼近總 RAM，且 8B 同級實測 decode 僅約 5.8 token/秒）；7B 已獲監工核准下載——首拉在 1.3GB/4.7GB 時因 CDN DNS 解析失敗中斷（診斷後 DNS 已恢復），已於原核准額度內重試，重試成功落地並驗證：寫碼 7/7 通過、工具呼叫閘門未過（詳見第 1 項），衍生標籤保留為 coding-only 候選；FCC 安裝待監工另核准——先審安裝腳本，再以本機 Ollama 單後端沙盒試裝，實測 FCC 轉接層能否解析此模型的工具輸出（金鑰不經手、雲端層暫不啟用）。
3. FCC 補全：監工裁示完全隔離、升級雙重同意（統帥＋小米）。Ubuntu WSL2 專用使用者 fcc-lab 試裝已完成（patched 釘版 v6.19.72、僅 Claude Code；guest 內 uv 0.13.14 與 Claude 2.1.345 為全新安裝，主機 uv／OpenCode 版本複驗不變）；FCC server 純本機後端實測結論見第 1 項——7B 代理工具閘門未過，輕量後端經一次修正迭代後工具迴路與內容皆通過。guest 服務已停用，隔離格（含 FCC、Claude、雙模型庫）保留供複驗。雲端擴充已完成：NIM Ultra 550B 檔位首試精確通過，路由定版為 Sonnet/Opus 雲端、Haiku 本機輕量、7B coding-only 直連；主機暫存金鑰檔已刪除，金鑰僅存於隔離格受管設定。Rule 287 落盤於監工核准本節結論後一併辦理。
4. 規則落盤：Rule 287 與 AGENTS9 細則經統帥核准後寫入，並同步雙端驗證（此步未執行前，本文件僅為沙盒藍圖)。

每一次擴充都不得改動已凍結的核心、閾值與正式測試權；需要改規範時，必須發布新版本並重新過統帥監工閘門。
