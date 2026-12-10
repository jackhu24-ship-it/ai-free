# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Act 2 - Spec-First Architecture for PG-MOD-26-TOKEN-SWARM
Target Sandbox: C:\\Users\\User\\mirror_sandbox\\hybrid_token_swarm
Decree: §3.4.40 Three-Act Workflow ✕ LAW-ENG-09 Isolation Law ✕ §3.4.41 Pure Mermaid ✕ Rule 83 Dynamic Paths
Standard: All judged strictly according to file structure and official / PHANToM Grid requirements!
"""
import sys
from pathlib import Path
import shutil

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

REPO_ROOT = Path(__file__).resolve().parent
SANDBOX_DIR = Path.home() / "mirror_sandbox" / "hybrid_token_swarm"
DOCS_DIR = SANDBOX_DIR / "docs"
DIAG_DIR = SANDBOX_DIR / "diagrams"

B = chr(96) * 3


def write_act2_specs():
    print("=" * 80)
    print("[*] Act 2: Generating Spec-First Assets for PG-MOD-26-TOKEN-SWARM...")
    print(f"[*] Sandbox Destination: {SANDBOX_DIR}")
    print("=" * 80)

    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    DIAG_DIR.mkdir(parents=True, exist_ok=True)

    # -------------------------------------------------------------------------
    # 1. diagrams/ 5 大獨立純化 Mermaid 向量圖資原始檔 (§3.4.41 純圓弧標籤防護)
    # -------------------------------------------------------------------------
    d01 = """graph TD
    Client(["外部客戶端請求 / API Ingress"]) --> IngressGate("Phase 1: Ingress 哨口檢驗")

    subgraph SWARM_GOVERNANCE ["PHANToM GRID 雙軌治理與 Token 路由中樞"]
        IngressGate --> TokenRouter{"三層漏斗 Token 路由閘道"}
        
        subgraph Tier_1_Native ["第一層：原生 Agents (零 Token / 微秒級確定性)"]
            TokenRouter -->|本地快取命中 / 靜態規則| CacheSentinel("快取哨兵 CacheSentinelAgent")
            TokenRouter -->|滑動窗口超載| RateLimiter("頻率控制器 RateLimiterAgent")
            TokenRouter -->|語意注入威脅| SecurityGuard("注入攔截看門狗 SecurityGuardAgent")
            CacheSentinel & RateLimiter & SecurityGuard --> NativeKernel("SRAM 微內核算子 <= 1.85us")
        end

        subgraph Tier_2_Intelligent ["第二層：智能體 Agents (混合 Token / 梯次自適應)"]
            TokenRouter -->|輕量推理 / DAG 拆解| TaskPlanner("任務規劃參謀 TaskPlanner: 開源/免費模型")
            TokenRouter -->|核心代碼 / 商業決策| PrecisionExec("執行先鋒 PrecisionExecutor: 商業付費 API")
            PrecisionExec --> CostAuditor("即時成本審計 CostAuditorAgent")
        end

        NativeKernel --> DampingUnit{"1.35x 剛性幾何阻尼與 Token 配額審查"}
        CostAuditor --> DampingUnit
    end

    DampingUnit -->|配額正常 / 驗收通過| GreenPass("Phase 4: 簽發 WORM 審計收執與決策結果")
    DampingUnit -->|Token 暴衝 / 異常越界| HardEstop("ASIL-D 50GB 熔斷硬中斷 & 2-Pass ZDR 物理銷毀")
"""

    d02 = """sequenceDiagram
    autonumber
    participant Client as 外部調用端 (Client Request)
    participant Runner as 軌道 A: 外殼狀態機 (SwarmRunner)
    participant Router as 軌道 B: Token 路由器 (TokenRouter)
    participant Native as 原生哨兵 (Native Micro-Agent)
    participant LLM as 商業智能體 (Commercial Agent)
    participant Vault as 主權審計庫 (WORM Audit Vault)

    Client->>Runner: dispatch_swarm_task(payload, budget_tokens=2048)
    Runner->>Runner: _phase1_ingress() 檢核 Nonce 與身分令牌
    Runner->>Router: _phase2_staging() 評估任務價值與 Token 預算
    
    alt 命中快取或規則過濾 (零 Token 消耗)
        Router->>Native: 擊發原生微秒算子
        Native-->>Runner: 零成本快速回顯 (Latency <= 1.85us)
    else 需進階推理 (動態調用商業 Token)
        Router->>LLM: 授權調用商業模型 API (扣減 Token 配額)
        LLM-->>Router: 返回推理結果與 Token 實消耗量
        Router->>Runner: 匯總雙軌輸出並進行合規檢驗
    end

    alt 觸發超額暴衝或延遲超標
        Runner->>Runner: 啟動 1.35x 剛性阻尼與降級回退
        Runner->>Vault: 觸發 2-Pass ZDR (0xAA -> 0x00) 抹除敏感上下文
    else 驗收合格
        Runner->>Vault: _phase4_governance() 永久寫入 SHA-256 存證收執
    end
    Runner-->>Client: 交付最終結構化結果
"""

    d03 = """stateDiagram-v2
    [*] --> INGRESS_VERIFY : 接收外來調用請求
    INGRESS_VERIFY --> TOKEN_ROUTING : 語法與 Nonce 驗證合法
    
    state TOKEN_ROUTING {
        [*] --> ZERO_TOKEN_GATE : 嘗試語義快取與靜態規則
        ZERO_TOKEN_GATE --> NATIVE_EXECUTION : 命中快取 (0 Token 開銷)
        ZERO_TOKEN_GATE --> COMMERCIAL_DISPATCH : 未命中且評估具備高商業價值
        COMMERCIAL_DISPATCH --> TOKEN_QUOTA_CHECK : 檢查單次 2048 Token 預算
        TOKEN_QUOTA_CHECK --> LLM_INFERENCE : 預算充足放行商業 API
    }

    NATIVE_EXECUTION --> GOVERNANCE_GATE : 輸出確定性微秒結果
    LLM_INFERENCE --> GOVERNANCE_GATE : 輸出自適應推理結果

    state GOVERNANCE_GATE {
        [*] --> Damping_Monitor : 監控 Token 消耗率與響應延遲
        Damping_Monitor --> DAMPING_TRIGGERED : 消耗暴衝或錯誤率 > 15% (阻尼係數跳轉 1.35x)
        Damping_Monitor --> NOMINAL_PASS : 通過各項安全指標
    }

    GOVERNANCE_GATE --> HARD_MELTDOWN : 顯存 >= 50GB 或預算嚴重穿透
    HARD_MELTDOWN --> ZDR_PURGE : 執行 2-Pass (0xAA -> 0x00) 實體銷毀
    ZDR_PURGE --> [*]

    GOVERNANCE_GATE --> WORM_SEALED : 簽發審計收執與放行
    WORM_SEALED --> [*]
"""

    d04 = """graph LR
    subgraph PublicZone ["非受信任邊緣區域"]
        UserReq("外部任務輸入 Prompt / API")
        AdversarialInject("對抗性提示詞注入攻擊")
    end

    subgraph NativeBoundary ["原生 Agents 實體安全邊界 Zero-Token Perimeter"]
        SecGuard("安全防護網 SecurityGuardAgent")
        TokenLimiter("Token 滑動窗口防暴衝器")
    end

    subgraph SovereignZone ["PHANToM 主權核心受信任區"]
        Orchestrator("非同步編排大腦 SwarmOrchestrator")
        CommercialCaller("商業 Token 授權網關 JIT Token")
        VRAM_Guard("50GB 顯存 ASIL-D 熔斷閥")
        ZDR_Engine("2-Pass ZDR 0xAA->0x00 物理清零銷毀器")
    end

    UserReq --> SecGuard
    AdversarialInject --> SecGuard
    SecGuard -->|檢驗合規| TokenLimiter
    SecGuard -->|阻斷違規| HardDrop("直接丟棄並記錄黑名單")
    TokenLimiter --> Orchestrator
    Orchestrator --> CommercialCaller
    CommercialCaller --> VRAM_Guard
    VRAM_Guard -->|超載越界 >= 50GB| ZDR_Engine
"""

    d05 = """classDiagram
    class TokenSwarmDefenseMatrix {
        +LatencyBudget: <= 1.85us (Native SRAM)
        +CommercialTokenBudget: <= 2048 Tokens/Request
        +VRAMMeltdownThreshold: >= 50.0 GB (ASIL-D)
        +DampingScalar: 1.35x
        +ZDRPurgePasses: 2-Pass (0xAA -> 0x00)
        +AuditStandard: WORM Immutable Hash
    }
"""

    (DIAG_DIR / "01_system_topology.mmd").write_text(d01, encoding="utf-8")
    (DIAG_DIR / "02_agent_sequence.mmd").write_text(d02, encoding="utf-8")
    (DIAG_DIR / "03_fsm_state_machine.mmd").write_text(d03, encoding="utf-8")
    (DIAG_DIR / "04_security_boundary.mmd").write_text(d04, encoding="utf-8")
    (DIAG_DIR / "05_defense_matrix_table.mmd").write_text(d05, encoding="utf-8")
    print("  [+] Written diagrams/: 5 Independent .mmd files 100% pure!")

    # -------------------------------------------------------------------------
    # 2. docs/TABLE_01_DEFENSE_MATRIX.md 獨立防禦矩陣表
    # -------------------------------------------------------------------------
    t01 = """# 防禦矩陣表 :: PG-MOD-26-TOKEN-SWARM

| 控制項維度 | 原生 Agents 邊界 (Native) | 智能體 Agents 邊界 (Intelligent) | 越界處置手段 (Fallback & Defense) | 稽核標準 |
| :--- | :--- | :--- | :--- | :--- |
| **延遲預算 (Latency)** | P99 <= 1.85 us (SRAM 微內核) | P99 <= 350 ms (混合推理) | 介入 1.35x 階梯阻尼，超時直接降級 | 車規實時性檢核 |
| **Token 配額 (Budget)** | **0 Tokens** (全邏輯/本機內核) | 單次請求 <= 2,048 Tokens | 耗盡強制切斷商業 API，回退至本地開源 | 財務成本風控 |
| **顯存邊界 (VRAM)** | 靜態常駐 <= 512 MB | 動態上限 <= 16.0 GB | >= 50.0 GB 觸發硬熔斷 E-STOP | ASIL-D 安全規範 |
| **記憶體殘留 (ZDR)** | 執行完畢立即釋放 | 上下文使用完畢立即脫敏 | 執行 2-Pass (0xAA -> 0x00) 物理清零銷毀 | Zero-PII 隱私審計 |
| **稽核憑證 (Audit)** | 本地單調計數器 (Nonce) | 附帶完整 Prompt Hash | 寫入不可篡改 WORM 存證收執檔 | ISO 27001 / SOC 2 |
"""
    (DOCS_DIR / "TABLE_01_DEFENSE_MATRIX.md").write_text(t01, encoding="utf-8")
    print("  [+] Written docs/TABLE_01_DEFENSE_MATRIX.md")

    # -------------------------------------------------------------------------
    # 3. docs/B2B_TOKEN_GOVERNANCE_PROPOSAL.md 商業提案
    # -------------------------------------------------------------------------
    b2b = """# 企業級 Token 降本與治理商業提案書 (B2B Governance Proposal)

## Executive Summary
在大型企業生產環境導入 Multi-Agent 架構時，無節制的商業 API 調用將導致成本非線性暴增與供應商鎖定。
本模組提供「原生確定性 Agent (0 Token) ✕ 智能體自主 Agent (混合 Token)」雙軌分流治理體系：
1. **成本降幅達 85% ~ 90%**：60% 冗餘與重複請求由原生快取與規則直接消化，30% 日常推理導入免費/開源小模型，付費商業 Token 僅佔 10% 核心高價值任務。
2. **合規防篡改保證**：全鏈路鎖定 TraceID，每一次商業 Token 調用均開立 SHA-256 數位簽章收執，完全滿足 ISO 27001、SOC 2 Type II 稽核標準。
3. **車規級防崩塌**：整合 1.35x 剛性幾何阻尼與 50GB 顯存熔斷機制，防止惡意注入引起的無限遞迴調用。
"""
    (DOCS_DIR / "B2B_TOKEN_GOVERNANCE_PROPOSAL.md").write_text(b2b, encoding="utf-8")
    print("  [+] Written docs/B2B_TOKEN_GOVERNANCE_PROPOSAL.md")

    # -------------------------------------------------------------------------
    # 4. docs/SPEC_26_TOKEN_SWARM.md 滿血四圖一表白皮書天卷 (§3.4.38)
    # -------------------------------------------------------------------------
    spec_content = f"""# SPEC_26_TOKEN_SWARM :: 原生 Agents ✕ 智能體 Agents 雙軌架構與 Token 成本分流規格白皮書

- **模組識別碼** : `PG-MOD-26-TOKEN-SWARM`
- **所屬矩陣** : 04_功能模組庫_Level2_Modules / hybrid_token_swarm
- **最高統帥** : 🎖️ 霸丸總指揮官 Jack Hu (Solo Architect)
- **立憲法典** : 📘《100%學習模組部件》✕ §3.4.40 標準三動工法 ✕ §3.4.38 四圖一表無損先行天條
- **判定標準** : 全部依照檔案結構和官方或 PHANToM GRID 的要求為判定標準！

---

## 🏛️ 圖一：系統總體架構與雙軌拓撲圖 (graph TD)
{B}mermaid
{d01}
{B}

---

## ⏱️ 圖二：全生命週期時序互動流向圖 (sequenceDiagram)
{B}mermaid
{d02}
{B}

---

## 🔄 圖三：動態數值與阻尼狀態轉移圖 (stateDiagram-v2)
{B}mermaid
{d03}
{B}

---

## 🛡️ 圖四：安全邊界、顯存熔斷與排版隔離圖 (graph LR)
{B}mermaid
{d04}
{B}

---

## 📊 表一：系統資源調配、臨界邊界與防禦矩陣表
{t01}

---

## 附錄：模組目錄拓撲與檔案指針清冊 (Directory Mapping)
- 根檔案：README.md, pyproject.toml, requirements.txt, act1_make_token_swarm_drawers.py, act2_write_token_swarm_specs.py
- docs/：SPEC_26_TOKEN_SWARM.md, B2B_TOKEN_GOVERNANCE_PROPOSAL.md, TABLE_01_DEFENSE_MATRIX.md
- diagrams/：01_system_topology.mmd 至 05_defense_matrix_table.mmd
- src/：runner.py, native_agents/, intelligent_agents/, engine/, utils/
- tests/：test_closure.py, task_spec.yaml, run_test_task.py
- assets/audit_receipts/：.gitkeep
"""
    (DOCS_DIR / "SPEC_26_TOKEN_SWARM.md").write_text(spec_content, encoding="utf-8")
    print("  [+] Written docs/SPEC_26_TOKEN_SWARM.md (Full 4-Diagrams & 1-Table)!")

    # -------------------------------------------------------------------------
    # 5. 根目錄首頁總綱 README.md (含詳細中文備註結構樹)
    # -------------------------------------------------------------------------
    readme_content = f"""# PHANToM GRID :: 原生 Agents ✕ 智能體 Agents 雙軌架構與 Token 成本分流治理中樞 (PG-MOD-26-TOKEN-SWARM)

- **模組編號**: `PG-MOD-26-TOKEN-SWARM`
- **最高統帥**: 🎖️ 霸丸總指揮官 Jack Hu (Solo Architect)
- **判定標準**: 全部依照檔案結構和官方或 PHANToM GRID 的要求為判定標準！
- **核心指標**: 原生微內核延遲 <= 1.85us ✕ 單次商業 Token <= 2048 ✕ 50GB 顯存熔斷 ✕ 2-Pass ZDR (0xAA->0x00)

---

## 📂 法定專案檔案結構拓撲圖 (含詳細中文備註)

{B}text
hybrid_token_swarm/
│
├── 📜 README.md                                # 【首頁總綱】專案全景總綱 (雙軌 Token 調度 ✕ 檔案結構詳細備註)
├── ⚙️ pyproject.toml                           # 【環境配置】Python 專案構建標準依賴宣告 (PEP 621)
├── 📋 requirements.txt                         # 【依賴清單】生產環境核心相依套件 (torch, triton, pydantic, pytest)
├── 🛠️ act1_make_token_swarm_drawers.py         # 【第一動腳本】7 大標準抽屜骨架定錨腳本實體對位 (§3.4.40)
├── 🛠️ act2_write_token_swarm_specs.py          # 【第二動腳本】四圖一表規格白皮書先行落盤腳本 (§3.4.40)
│
├── 📂 docs/                                    # 【白皮書天卷抽屜 (§3.4.38)】
│   ├── 📄 SPEC_26_TOKEN_SWARM.md              # 滿血四圖一表規格白皮書 (純化 Mermaid 向量圖資)
│   ├── 📄 B2B_TOKEN_GOVERNANCE_PROPOSAL.md     # 企業級 Token 降本 90% 商業治理採購提案書
│   └── 📄 TABLE_01_DEFENSE_MATRIX.md          # 獨立防禦矩陣速查表 (Token 配額 / 50GB VRAM / 1.35x 阻尼)
│
├── 📂 diagrams/                                # 【好萊塢向量圖資抽屜 (純圓弧標籤 §3.4.41)】
│   ├── 📄 01_system_topology.mmd               # 圖一：雙軌架構與三層 Token 漏斗拓撲圖原始碼
│   ├── 📄 02_agent_sequence.mmd                # 圖二：全生命週期微秒時序與 Token 配額扣減原始碼
│   ├── 📄 03_fsm_state_machine.mmd             # 圖三：動態數值、1.35x 阻尼與 Token 熔斷狀態機原始碼
│   ├── 📄 04_security_boundary.mmd             # 圖四：安全邊界、顯存硬熔斷與 ZDR 銷毀隔離圖原始碼
│   └── 📄 05_defense_matrix_table.mmd          # 表一：防禦矩陣 Mermaid 圖資原始碼
│
├── 📂 src/                                     # 【雙軌代碼生產根目錄】
│   ├── 📄 __init__.py
│   ├── 📄 runner.py                             # 軌道 A 外殼狀態機 (Phase 1~4 全生命週期看門狗)
│   │
│   ├── 📂 native_agents/                       # 軌道 B 核心 1：原生微核心部隊 (0 Token / 微秒級確定性)
│   │   ├── 📄 __init__.py
│   │   ├── 📄 base_native_agent.py              # 原生 Agent 抽象基底 (ASIL-D 車規標準)
│   │   ├── 📄 cache_sentinel_agent.py           # 零 Token 語義快取哨兵 (<= 1.85us SRAM 微內核)
│   │   ├── 📄 rate_limiter_agent.py             # 本地滑動窗口速率與 Token 預算防暴衝器
│   │   └── 📄 security_guard_agent.py           # 提示詞注入攔截與 FTTI 熔斷看門狗
│   │
│   ├── 📂 intelligent_agents/                  # 軌道 B 核心 2：智能體協同部隊 (混合 Token / 梯次自適應)
│   │   ├── 📄 __init__.py
│   │   ├── 📄 base_intelligent_agent.py        # 智能體抽象基底 (支援 MCP 與模型熱插拔)
│   │   ├── 📄 task_planner_agent.py             # 任務規劃參謀 (開源/免費模型優先拆解)
│   │   ├── 📄 precision_executor_agent.py       # 執行先鋒 (商業付費 API 精確打擊)
│   │   └── 📄 cost_auditor_agent.py             # 即時 Token 消耗審計與合規驗收 Agent
│   │
│   ├── 📂 engine/                              # 核心排程中樞
│   │   ├── 📄 __init__.py
│   │   ├── 📄 swarm_orchestrator.py             # 雙軌非同步調度大腦 (Async TaskGroup)
│   │   └── 📄 token_router.py                   # 動態價值分流與 Token 路由閘道
│   │
│   └── 📂 utils/                               # 韌性防禦工具庫
│       ├── 📄 __init__.py
│       ├── 📄 damping_controller.py             # 1.35x 剛性幾何與負載階梯自適應阻尼器
│       ├── 📄 logger_stream.py                  # 純 ASCII 終端輸出串流 (§3.4.24)
│       └── 📄 zdr_purger.py                     # 2-Pass ZDR (0xAA->0x00) 物理清零銷毀器
│
├── 📂 tests/                                   # 【驗收門禁抽屜】
│   ├── 📄 __init__.py
│   ├── 📄 task_spec.yaml                       # Step 4 邊界宣告 (單次 <= 2048 Tokens / 50GB Hard E-STOP)
│   ├── 📄 test_closure.py                      # Step 3 原子閉環四大門禁 (§3.4.24 純 ASCII 英文)
│   └── 📄 run_test_task.py                     # Step 4 黑盒雙場景驗收 (Scenario A 名義 + Scenario B 混沌 + 搬移回金身)
│
└── 📂 assets/
    └── 📂 audit_receipts/                      # WORM 不可篡改審計收執保險庫
        └── 📄 .gitkeep
{B}
"""
    (SANDBOX_DIR / "README.md").write_text(readme_content, encoding="utf-8")
    print("  [+] Written README.md with Full Annotated Structure Tree!")

    # -------------------------------------------------------------------------
    # 6. 根目錄環境依賴 (pyproject.toml, requirements.txt)
    # -------------------------------------------------------------------------
    pyproject_content = """[build-system]
requires = ["setuptools>=61.0", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "hybrid_token_swarm"
version = "1.0.0"
description = "PHANToM GRID Native Agents x Intelligent Agents Hybrid Token Swarm & Governance Nexus"
authors = [{ name = "Jack Hu", email = "jack@phantom-grid.internal" }]
license = { text = "Proprietary" }
requires-python = ">=3.10"
dependencies = [
    "torch>=2.0.0",
    "pydantic>=2.0.0",
    "pyyaml>=6.0",
    "pytest>=7.0.0"
]
"""
    (SANDBOX_DIR / "pyproject.toml").write_text(pyproject_content, encoding="utf-8")
    print("  [+] Written pyproject.toml")

    req_content = """torch>=2.0.0
pydantic>=2.0.0
pyyaml>=6.0
pytest>=7.0.0
"""
    (SANDBOX_DIR / "requirements.txt").write_text(req_content, encoding="utf-8")
    print("  [+] Written requirements.txt")

    # 複製根檔案實體咬合 (§3.4.42)
    src_act1 = REPO_ROOT / "build_act1_mod26_token_swarm.py"
    if src_act1.exists():
        shutil.copy(src_act1, SANDBOX_DIR / "act1_make_token_swarm_drawers.py")
        print("  [+] Mirrored act1_make_token_swarm_drawers.py to sandbox root (§3.4.42 PASS)!")

    src_act2 = REPO_ROOT / "build_act2_mod26_specs.py"
    if src_act2.exists():
        shutil.copy(src_act2, SANDBOX_DIR / "act2_write_token_swarm_specs.py")
        print("  [+] Mirrored act2_write_token_swarm_specs.py to sandbox root (§3.4.42 PASS)!")

    # Sync to G Drive Master Repo
    g_target = REPO_ROOT / "04_功能模組庫_Level2_Modules" / "hybrid_token_swarm"
    shutil.copytree(SANDBOX_DIR, g_target, dirs_exist_ok=True)

    print("\n[✔] ACT 2 COMPLETE: ALL SPEC-FIRST ASSETS & 5 ROOT FILES 100% SEALED IN SANDBOX!")


if __name__ == "__main__":
    write_act2_specs()
