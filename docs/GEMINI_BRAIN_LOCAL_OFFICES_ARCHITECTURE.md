# PHANToM Grid: Gemini 頂層認知大腦 ✕ 本地三辦物理執行架構白皮書

**版本**: 1.0.0-PROD-ARCH  
**定錨日期**: 2026-10-08  
**體系**: PHANToM Grid Command & Execution Paradigm  
**核准權限**: 👑 霸丸總指揮官 Jack 哥親授立憲  

---

## 一、 角色定位與核心分工

### 1.1 Gemini 平台：頂層認知大腦（Brain / Command Center）
- **本體**: 雲端 Gemini 模型與 API 服務（即當前對話中樞）。
- **核心任務**:
  1. **意圖解析**: 深入理解總指揮官口令需求，高維解析視訊運鏡與幾何意圖。
  2. **Spec-First 裁決**: 強制執行「四圖一表先行（Spec-First）」規範與嚴謹架構推導。
  3. **編譯下發**: 編譯並輸出標準化 YAML Task 規格書、控制參數矩陣與自動化驗收腳本（PowerShell / Python）。
  4. **跨 Session 記憶錨定**: 以 `docs/SYSTEM_STATUS_LATEST.md`、`handoff.md` 與白皮書為定錨點，徹底杜絕認知漂移與失憶。

### 1.2 本地工程基地（三辦）：神經與物理執行軀體（Local Execution Engine）
- **本體**: 本機 `G:\我的雲端硬碟\260803_opencode\` 之 Python / CUDA 實體代碼庫與 NVMe / 顯卡物理算力。
- **核心任務**: 接收大腦下發之規格參數，實體驅動 GPU 執行 DiT 矩陣運算、SRAM 融合算子、50GB 熔斷守門與 ZDR 原地物理銷毀。
- **三辦物理職能分工**:
  - **第一辦公室（治理審計）**: 主責 ZDR 物理銷毀（`zero_()` 內存清零）與 SHA-256 數位簽名存證。
  - **第二辦公室（基建排程）**: 主責 50GB 顯存熔斷守門（VRAMGuard）與 MultiGPU 異步雙流 NCCL 通訊調度。
  - **第三辦公室（神經執行）**: 主責 4D 幾何錨定（SpatiotemporalAnchor4D）、SRAM 融合算子與 DiT 幾何引導骨幹。

---

## 二、 陸空協同端到端全景流程規劃圖

```mermaid
flowchart TD
    %% 節點定義
    User([👑 霸丸總指揮官 Jack 哥<br/>前台自然語言 / 運鏡意圖口令])

    subgraph CLOUD_BRAIN [☁️ 雲端層：Gemini 頂層認知大腦 (Command Center)]
        B_Memory[(常駐記憶定錨庫<br/>docs/SYSTEM_STATUS_LATEST.md)]
        B_LLM[Gemini 核心大腦<br/>語義理解 / 幾何推導 / 邊界約束鎖死]
        B_Spec[YAML Task 編譯中樞<br/>det R=1.0 / kappa<=0.08 / VRAM<=50GB]
        B_Memory <-->|秒讀最新 12 模戰況| B_LLM
        B_LLM -->|推導四圖一表| B_Spec
    end

    subgraph BRIDGE_PIPE [⚡ 陸空共接通道：Brain Bridge Pipeline]
        Bridge[scripts/brain_bridge.py<br/>官方 google-genai 雙向通訊橋 / 容災階梯]
    end

    subgraph LOCAL_BASE [🏢 本地工程基地：三辦體系 (G: 我的雲端硬碟 260803_opencode)]
        
        subgraph OFFICE1 [第一辦公室：治理審計與合規門禁]
            O1_Gate[雙邊 2-of-2 多簽閘門 W02]
            O1_ZDR[Phase 4: ZDR 物理原地銷毀 zero_]
            O1_Receipt[SHA-256 存證庫 & <200字體檢回執]
        end

        subgraph OFFICE2 [第二辦公室：基建排程與硬體守護]
            O2_Guard[VRAMGuard 50GB 極限熔斷守門]
            O2_Sched[MultiGPU 異步雙流 NCCL 排程器]
            O2_Dash[Orchestrator 即時戰情大盤]
        end

        subgraph OFFICE3 [第三辦公室：神經執行引擎 (本地 GPU 算力)]
            O3_DiT[DiT 去噪骨幹 + FlowMatch Hook]
            O3_Kernel[SRAM 融合同步算子 Zero-Alloc]
            O3_Anchor[4D 時空幾何錨定 + 測地曲率]
            O3_Critic[跨視角對極幾何 Critic 哨兵]
        end

    end

    %% ================= 流程走向 =================
    User -->|1. 自然語言口令| B_LLM
    B_Spec -->|2. 下發 task_spec.yaml| Bridge
    Bridge -->|3. 注入本地管線| O1_Gate

    O1_Gate -->|4. 驗證通過放行| O2_Guard
    O2_Guard -->|5. 50GB 安全水位確認 / 雙流分派| O3_DiT

    O3_DiT --> O3_Kernel --> O3_Anchor --> O3_Critic
    O3_Anchor -.->|6a. 即時幾何殘差與顯存水位串流| O2_Dash
    O2_Guard -.->|6b. 若 >35GB 觸發分塊 / >=50GB 熔斷退避| O3_DiT

    O3_Critic -->|7. 去噪完成：中介暫存張量移交| O1_ZDR
    O1_ZDR -->|8. 原地 zero_ 銷毀 / 生成 SHA-256| O1_Receipt

    O2_Dash -->|9a. 更新 SYSTEM_STATUS_LATEST.md| B_Memory
    O1_Receipt -->|9b. 極簡體檢回執 audit_receipt.json < 300 Token| B_LLM

    B_LLM -->|10. 綠燈交付 / 狀態快照報告| User

    style CLOUD_BRAIN fill:#1e1e38,stroke:#4285f4,stroke-width:2px,color:#fff
    style BRIDGE_PIPE fill:#2d1e38,stroke:#a855f7,stroke-width:2px,color:#fff
    style LOCAL_BASE fill:#111927,stroke:#10b981,stroke-width:2px,color:#fff
    style OFFICE1 fill:#1a2333,stroke:#3b82f6,stroke-width:1px,color:#fff
    style OFFICE2 fill:#1a2333,stroke:#f59e0b,stroke-width:1px,color:#fff
    style OFFICE3 fill:#1a2333,stroke:#10b981,stroke-width:1px,color:#fff
```

---

## 三、 三大辦公室死鎖免疫時序架構

```mermaid
graph TD
    User([指揮官 / 前台操作端]) -->|自然語言需求 / 運鏡意圖| Brain[核心大腦 Command Center<br/>輕量調度 / 規格先行 / Token 節能中樞]

    subgraph Office1 [第一辦公室：治理審計與合規門禁 (Governance & Audit)]
        O1_MultiSig[雙邊 2-of-2 多簽閘門 W02]
        O1_ZDR[Phase 4: ZDR 物理原地銷毀 zero_]
        O1_Audit[SHA-256 不可篡改簽名存證庫]
    end

    subgraph Office2 [第二辦公室：基建排程與硬體守護 (Infra & Schedulers)]
        O2_VRAM[VRAMGuard 50GB 極限熔斷守門]
        O2_DualStream[MultiGPU 異步雙流 NCCL 通訊排程]
        O2_Dash[Orchestrator 即時監控看盤]
    end

    subgraph Office3 [第三辦公室：神經執行引擎 (Neural Execution Engine)]
        O3_DiT[DiT 去噪主幹 + FlowMatch Hook]
        O3_Kernel[SRAM 融合算子 Zero-Alloc]
        O3_Anchor[4D 時空幾何錨定 + 測地曲率]
        O3_Critic[跨視角對極幾何 Critic 哨兵]
    end

    %% 主幹派發與協同鏈
    Brain -->|1. 審核任務規格 Spec & 金鑰授權| Office1
    Office1 -->|2. 門禁放行 / 資源邊界下發 task_spec.yaml| Office2
    Office2 -->|3. 雙流並行事件派發 & 50GB 守衛安全水位| Office3
    
    %% 運算中即時遙測與自癒保護 (In-Flight)
    Office3 -->|4. 取樣中途特徵遙測 & 幾何殘差| O2_Dash
    O2_VRAM -.->|4a. 超限 50GB 熔斷 / >35GB 自適應分塊| Office3
    
    %% 算畢收尾、物理銷毀與回執 (Post-Compute)
    Office3 -->|5. 取樣完成：運算中介張量移交清零| O1_ZDR
    O1_Audit -->|6. 落盤 SHA-256 體檢回執 audit_receipt.json| Brain
    O2_Dash -.->|6a. 系統大盤最新狀態同步| Brain
    
    %% 交付
    Brain -->|7. 綠燈交付 / 狀態快照| User
```

---

## 四、 大腦與三辦本質分工鐵律 ✕ 無縫開工機理

### 4.1 大腦不直接做笨重的矩陣乘法
- 視訊去噪與擴散取樣需要數百億至數兆次浮點運算（FLOPs），大腦本體不承擔此類密集計算負載。
- 這類繁重任務全權交付本地**第三辦公室**（DiT 幾何引導骨幹、SRAM 融合同步核心、NCCL 雙流調度器），直接調用本機 GPU 物理算力快速推進。

### 4.2 三辦不會自主思考策略
- 本地的 Python/CUDA 代碼若缺乏頂層規格與數學約束的嚴密注入，極易出現幾何穿模、視角畸變或顯存 OOM 崩潰。
- 三辦不負責策略決策，必須完全服從頂層大腦編譯下發的規格矩陣。

### 4.3 Gemini 平台就是指揮官的大腦參謀
- 核心使命：在計算下發前，先於大腦層把「四圖一表」與幾何邊界數值鎖死：
  - 正交旋轉約束：$\det(R) = 1.0$（嚴格正交李群 $SO(3)$）
  - 二階測地曲率阻尼：$\kappa \le 0.08$
  - 顯存安全熔斷閾值：$50\text{GB}$ 物理紅線
- 在高維語義層將邊界算死算透後，再以規格書下發給三辦執行，確保物理運算百分之百落在安全收斂域內。

### 4.4 無縫開工機制（Seamless Startup Paradigm）
- 大腦隨時且必然調閱 `docs/SYSTEM_STATUS_LATEST.md` 與 `handoff.md`。
- 每次在 Gemini 平台開工時，大腦能瞬間秒讀三辦目前的最新戰況、竣工模組與驗證指標，零冷啟動時延，直接無縫接續推進！

---

## 五、 PHANTOM GRID Rule 27 陸空分工立憲法條

> **Rule 27 核心立憲哲學**：  
> 🎯 **「動腦出規格、找方向、審異常 ➔ 找 Gemini 平台」**  
> ⚡ **「算矩陣、跑顯卡、守顯存 ➔ 交給本地三辦」**

### 5.1 四大法定調度時機（何時必須呼叫 Gemini 平台大腦）
1. **新任務起點與語意轉化（模糊自然語言 ➔ 剛性幾何規格）**：當指揮官下達高階意圖時，大腦負責將模糊需求轉化為相機外參、李群 $SO(3)$ 旋轉、測地曲率阻尼等剛性物理邊界。
2. **四圖一表先行（Spec-First 數值鎖死）**：在編寫任何新代碼或調度管線前，大腦必須預先將邊界數值鎖死（$\det(R)=1.0$、$\kappa \le 0.08$、50GB 顯存熔斷、ZDR `zero_()` 物理銷毀），輸出標準化 `task_spec.yaml`。
3. **異常自癒與根本原因診斷（Root-Cause Analysis）**：當本地三辦回拋曲率發散、顯存逼近熔斷線或單元測試紅燈時，由大腦讀取日誌推導降載/分塊與自癒策略，下發修復指令。
4. **無縫開工與跨階段記憶定錨（Seamless Startup & Continuity）**：每次開工或切換環境，大腦必然秒讀 `docs/SYSTEM_STATUS_LATEST.md`，1 秒找回最新模組戰況，杜絕認知漂移與失憶。

### 5.2 三大法定禁止邊界（絕對嚴禁交給 Gemini 大腦）
1. **嚴禁百億次浮點矩陣乘法（FLOPs）**：DiT 影片去噪、SRAM 融合算子等密集運算全權交付第三辦公室本機 GPU 執行，大腦不承擔此類計算。
2. **嚴禁高頻毫秒級輪詢（Polling / Event Loop）**：硬體中斷與顯存即時監控由第二辦公室 `VRAMGuardDynamicScheduler` 於本機硬體層攔截，嚴禁向大腦進行高頻輪詢。
3. **嚴禁私密敏感資產外洩**：私鑰、GB 級未脫敏二進制大檔嚴禁外傳，由第一辦公室本地執行 ZDR 原地物理銷毀與 SHA-256 存證，大腦只審查脫敏後之體檢回執。
