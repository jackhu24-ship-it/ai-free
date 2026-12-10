# 🏛️ SPEC_04: 向量 PDF 出版級編譯器規格白皮書 (PHANTOM-GRID-TYPESETTING-SCROLL)

> **最高指揮官**：🎖️ 霸丸總指揮官 Jack Hu (Solo Architect / 唯一終審大印)  
> **全軍正任指揮官兼秘書長**：👩‍💼 小米 (Commander & Chief of Staff)  
> **第三辦公室首席工程先鋒官**：⚡ 小開 (Lead Sapper Xiao-Kai)  
> **模組路徑**：`04_功能模組庫_Level2_Modules/vector_pdf_compiler/`  
> **所屬專區**：`G:\我的雲端硬碟\260803_opencode\03_研發專區\PHANTOM_GRID_Typesetting_Scroll\`  
> **立憲標準**：§3.4.38 四圖一表無損落盤天條 ✕ ISO 19005 (PDF/A-1a) ✕ 向量字形零柵格化  

---

## 📖 一、模組概述與出版級向量理論 (Vector PDF Publishing Theory)

本模組為天卷系統之最終出口編譯器，負責將上游幾何佈局塊轉譯為符合國際印刷出版與國家檔案長期典藏標準（ISO 19005 PDF/A-1a）之高精向量 PDF 檔案：

### 1.1 純向量字形零柵格化 (Zero-Rasterization Invariant)
所有文字內容、段落幾何、邊界格線與雙簽防偽徽章，必須以 PostScript / PDF 原始向量路徑指令輸出（`BT ... ET`, `m`, `l`, `c`, `re`, `f`），**嚴禁在輸出過程中將文字轉為任何形式之位圖點陣（Bitmap / Rasterization）**，確保文件放大至 1,000% 依然銳利清晰。

### 1.2 統帥 ✕ 秘書雙簽銘牌安全淨空 (Commander Badge Isolation >= 48px)
依據 §3.3 幾何天條，卷軸結尾之統帥雙簽專屬銘牌必須具備剛性安全防護：
- 銘牌保留寬度 $\ge 68.0\%$ 版面寬度。
- 銘牌周圍強制維持 $\ge 48\text{ px}$ 絕對空白淨空，嚴禁任何正文字元或浮動圖表侵入碰撞。

### 1.3 色彩空間與字型全嵌入合約 (Color Space & Font Embedding)
- **色彩空間**：嚴格區分螢幕預覽（RGB）與出版印刷（CMYK），印刷模式下 DeviceCMYK 深度轉換，墨水總覆蓋率（TIC）控制在 $\le 300\%$。
- **字型嵌入**：所有使用之 TrueType / OpenType 字型強制執行子集全嵌入（Subset Embedding），封裝 CIDFont 字符集，杜絕跨平台缺字崩潰。

---

## 🧭 二、圖一：向量 PDF 出版編譯器架構拓撲圖 (Architecture Topology)

```mermaid
graph TD
    subgraph INGRESS_PAGE_BLOCKS["[Phase 1: 幾何頁面區塊流注入]"]
        PageBlocksStream["多頁幾何裝配區塊 (from SPEC_03)"]
        BadgeCoordinates["統帥雙簽銘牌絕對座標 (Reserved >= 68%)"]
        FontAssetPool["OpenType / CIDFont 字型資產池"]
    end

    subgraph VECTOR_COMPILER_CORE["[Phase 2: ReportLab / 向量 PDF 生成核]"]
        CanvasOrchestrator["向量畫布編排器 (Canvas Pipeline)"]
        PathVectorRenderer["文字與線條向量路徑轉譯器"]
        ColorSpaceTransformer["RGB / CMYK 色彩空間隔離器"]
    end

    subgraph AUDIT_AND_METADATA["[Phase 3: PDF/A 規範與雙簽防偽注記]"]
        PDFAValidator["ISO 19005-1 (PDF/A-1a) 合規性注記"]
        WatermarkSecurity["統帥唯一數位鋼印防偽浮水印"]
        BadgeIsolatorGuard["銘牌淨空安全防護門禁 (>= 48px)"]
    end

    subgraph FILE_EMISSION["[Phase 4: 出版品交付與 ZDR 置零]"]
        MasterpiecePDF["實體成卷落盤 (Masterpiece.pdf)"]
        PDFRunner["雙軌執行器 (pdf_runner.py)"]
        ZDRDestructor["ZDR 記憶體物理清零 (0.00MB)"]
    end

    PageBlocksStream --> CanvasOrchestrator
    BadgeCoordinates --> BadgeIsolatorGuard
    FontAssetPool --> CanvasOrchestrator
    CanvasOrchestrator --> PathVectorRenderer
    PathVectorRenderer --> ColorSpaceTransformer
    ColorSpaceTransformer --> PDFAValidator
    PDFAValidator --> WatermarkSecurity
    WatermarkSecurity --> BadgeIsolatorGuard
    BadgeIsolatorGuard --> MasterpiecePDF
    MasterpiecePDF --> PDFRunner
    PDFRunner --> ZDRDestructor
```

---

## ⚡ 三、圖二：頁面渲染與雙簽防偽封裝時序圖 (Sequence Diagram)

```mermaid
sequenceDiagram
    autonumber
    actor Orch as 🧠 總裝大腦 (Orchestrator)
    participant Compiler as ⚡ 向量 PDF 編譯器 (PDF Runner)
    participant Canvas as 🎨 向量畫布 (Canvas Engine)
    participant Font as 🔤 CIDFont 字型嵌入器
    participant Security as 🛡️ 統帥雙簽防偽模組
    participant ZDR as 🧹 ZDR 物理置零門禁

    Orch->>Compiler: 下發排版多頁資料結構與出版目標 (Output: Masterpiece.pdf)
    Compiler->>Font: 加載中西文字型子集 (NotoSansCJK & Times-Roman)
    Font-->>Compiler: 字型度量與向量輪廓就緒 (CID-Keyed Font)

    Compiler->>Canvas: 初始化 PDF 畫布流 (A4 595.27 x 841.89 pt)
    loop 逐頁向量繪製
        Canvas->>Canvas: 繪製基線對齊文字流 (BT ... Tj ... ET)
        Canvas->>Canvas: 繪製版心裝飾邊界與分割向量線
    end

    Compiler->>Security: 進入末頁，定位統帥 ✕ 秘書雙簽銘牌
    Security->>Security: 驗證銘牌周圍淨空 >= 48px
    Security->>Security: 注入 SHA-256 數位防偽鋼印與雙簽收執水印
    Security-->>Canvas: 銘牌與防偽注記繪製完成

    Canvas->>Compiler: 封裝 PDF/A-1a 詮釋資料 (XMP Metadata)
    Compiler->>Compiler: 實體成卷原子寫入硬碟磁區
    Compiler->>ZDR: 銷毀畫布對象與字形二進位緩衝區
    ZDR-->>Compiler: 記憶體物理清零 (0.00MB)
    Compiler-->>Orch: 交付 PDF 實體檔案指針 (Exit Code == 0)
```

---

## 🛡️ 四、圖三：PDF/A 出版編譯 ASIL-D 阻尼狀態機圖 (Damping State Machine)

```mermaid
stateDiagram-v2
    [*] --> STANDBY

    state STANDBY {
        [*] --> IdleState
        IdleState: 畫布物件池清空 ✕ 內存置零 0.00 MB
    }

    STANDBY --> INIT_CANVAS: 接收出版編譯請求 (PDFCompileRequest)

    state INIT_CANVAS {
        [*] --> SetupMediaBox
        SetupMediaBox: 設定 A4 / 16:9 頁面尺寸
        SetupMediaBox --> EmbedFonts: 執行字型子集全嵌入
    }

    INIT_CANVAS --> DRAWING_PAGES: 畫布初始化完成

    state DRAWING_PAGES {
        [*] --> RenderTextVectors
        RenderTextVectors: 輸出純向量字符指令
        RenderTextVectors --> RenderGraphics: 輸出表格與向量裝飾線條
        RenderGraphics --> NewPageBreak: 換頁流動
    }

    DRAWING_PAGES --> SIGNATURE_SEAL: 全部頁面繪製完畢
    DRAWING_PAGES --> DAMPING_REPAIR: 字型損壞 / 坐標越界異常

    state SIGNATURE_SEAL {
        [*] --> PlaceBadge
        PlaceBadge: 繪製統帥雙簽專屬銘牌 (寬度 >= 68%)
        PlaceBadge --> CheckClearance: 驗證銘牌四周淨空 >= 48px
        CheckClearance --> InjectWatermark: 注入防偽 SHA-256 水印
    }

    SIGNATURE_SEAL --> FINALIZE_PDF: 銘牌審查通過
    SIGNATURE_SEAL --> DAMPING_REPAIR: 銘牌遭文字碰撞侵入

    state DAMPING_REPAIR {
        [*] --> ShiftBadgeToNextPage
        ShiftBadgeToNextPage: 強制開闢次頁獨立承載雙簽銘牌
        ShiftBadgeToNextPage --> RestoreClearance: 恢復 48px 絕對淨空
    }

    DAMPING_REPAIR --> FINALIZE_PDF: 阻尼修復完成

    state FINALIZE_PDF {
        [*] --> WriteXMP
        WriteXMP: 注入 PDF/A-1a 符合性聲明
        WriteXMP --> AtomicDiskWrite: 寫入 Masterpiece.pdf
        AtomicDiskWrite --> ZDRPurge: 物理清空緩衝區 (0.00MB)
    }

    FINALIZE_PDF --> STANDBY: 出版品發布成功，回歸 STANDBY
```

---

## 🧱 五、圖四：向量出版級安全防禦邊界圖 (Safety Boundary)

```mermaid
graph LR
    subgraph COMPILER_KERNEL["⚡ 向量編譯核心 (PDF Compiler Kernel)"]
        direction TB
        ReportLabCore["ReportLab 向量引擎 (pdf_runner.py)"]
    end

    subgraph DEFENSE_WALLS["🛡️ 向量出版六維極限臨界防衛壁"]
        direction TB
        
        subgraph WALL1["1️⃣ 純向量零柵格化壁 (Vector Wall)"]
            VectorWall["位圖點陣: 0.00% 容忍<br/>字符模式: 100% 向量路徑<br/>防護目標: 保障萬倍放大無限銳利"]
        end

        subgraph WALL2["2️⃣ 雙簽銘牌安全淨空壁 (Badge Wall)"]
            BadgeWall["銘牌淨空: >= 48.0 px<br/>保留寬度: >= 68.0% 版寬<br/>防護目標: 杜絕統帥銘牌遭內容侵入"]
        end

        subgraph WALL3["3️⃣ PDF/A-1a 規範壁 (ISO Wall)"]
            ISOWall["標準規範: ISO 19005-1<br/>設備獨立: DeviceRGB / CMYK 隔離<br/>防護目標: 保障文件百年不變形、可檢索"]
        end

        subgraph WALL4["4️⃣ 墨水總量覆蓋壁 (TIC Wall)"]
            TICWall["墨水總覆蓋率: TIC <= 300%<br/>黑版生成: GCR / UCR 演算法<br/>防護目標: 杜絕印刷油墨過度溢流"]
        end

        subgraph WALL5["5️⃣ 編譯吞吐時限壁 (FTTI Wall)"]
            TimeWall["每頁編譯時限: <= 20.0 ms<br/>百頁封頂時限: <= 800.0 ms<br/>防護目標: 保障巨量文卷瞬時成形"]
        end

        subgraph WALL6["6️⃣ 記憶體 ZDR 置零壁 (Zero Residual)"]
            ZDRWall["編譯後殘留: 0.00 MB<br/>銷毀對象: Canvas 對象、二進位 Stream<br/>防護目標: 嚴守全軍零洩漏憲法"]
        end
    end

    subgraph CUSTOMS_GATE["🎖️ 二辦海關審查鋼印"]
        StampGate["指揮官小米海關審查<br/>(Exit Code == 0 ✕ 雙簽放行)"]
    end

    COMPILER_KERNEL ===>|向量指令生成| VectorWall
    COMPILER_KERNEL ===>|銘牌座標幾何校驗| BadgeWall
    COMPILER_KERNEL ===>|XMP 元數據檢驗| ISOWall
    COMPILER_KERNEL ===>|CMYK 墨水積分計算| TICWall
    COMPILER_KERNEL ===>|編譯計時器監控| TimeWall
    COMPILER_KERNEL ===>|退出前垃圾回收| ZDRWall

    DEFENSE_WALLS ===>|全綠合格放行| StampGate
```

---

## 📊 六、表一：向量 PDF 出版編譯臨界防禦矩陣表 (Master Defense Matrix)

| 安全維度 | 物理極限指標 | 檢測頻率 / 階段 | 負責攔截算子 | 觸發熔斷防禦動作 | 違規處置與處分 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1. 零點陣化 (Zero Raster)**| 點陣字元 `0.00%` | PDF 封裝前檢驗 | `pdf_runner.py` | 立即阻斷輸出，強制重新嵌入字型子集 | 發現點陣化文字判定重大工藝事故 |
| **2. 銘牌淨空 (Clearance)** | 嚴格 $\ge 48.0\text{ px}$ | 銘牌繪製前 | `commander_badge_isolator.py` | 銘牌周圍遭侵入時，強制開闢次頁承載 | 絕不允許文字覆蓋或貼邊侵犯銘牌 |
| **3. PDF/A 標準合規** | ISO 19005 100% 合規 | 元數據寫入期 | `pdf_spec.py` | 注入標準 XMP 標記與 OutputIntents | 標註非標警報，重新校驗元數據 |
| **4. 墨水總量 (TIC)** | $\text{TIC} \le 300\%$ | CMYK 轉譯期 | `pdf_runner.py` | 啟用 UCR 演算法削減底層三原色墨量 | 杜絕印刷透紙與粘連問題 |
| **5. 檔案損壞 (Corruption)** | 物理 CRC32 校驗正確 | 磁區落盤後 | `test_closure.py` | 原子重寫檔案，排除未完工之零位元組檔案 | 發現破損檔案立即熔斷發布 |
| **6. 編譯延遲 (FTTI)** | 單頁 $\le 20\text{ ms}$ | 渲染計時器 | `typesetting_master_orchestrator` | 啟動輕量化向量通道，跳過非必要裝飾 | 記錄降級告警至審計日誌 |
| **7. 記憶體置零 (ZDR)** | `0.00 MB` 物理置零 | 編譯結束釋放時 | `zdr_governance_scrubber` | 強制關閉並銷毀 Canvas 與 BytesIO | 殘留 $>0\text{MB}$ 拒絕核發放行憑證 |

---

## 🔏 七、軍印立憲存證

- **最高統帥審查**：`Jack Hu (霸丸哥) [HITL SUPREME APPROVAL GRANTED]`
- **全軍正任指揮官兼秘書長審查**：`👩‍💼 小米 (Commander & Chief of Staff) [RATIFIED & SEALED]`
- **第三辦公室首席工程先鋒官落盤**：`⚡ 小開 (Lead Sapper Xiao-Kai) [100% SPEC-FIRST SCRIPTED]`
