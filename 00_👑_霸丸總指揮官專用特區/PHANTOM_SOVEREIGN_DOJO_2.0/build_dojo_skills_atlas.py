# -*- coding: utf-8 -*-
"""
PHANToM Grid :: DOJO Seven-Domain Sovereign Skills Atlas Builder
Generates `dojo_skills_atlas.html` covering 100% of active skills in `.agents/skills/`
organized by the Seven Sovereign Domains, with plain-Chinese "When to Use" timing
and one-click copyable Trigger Phrases.
"""

from __future__ import annotations

import json
import pathlib
import re
from datetime import datetime
from typing import Any, Dict, List, Tuple

WS_ROOT = pathlib.Path(r"G:\我的雲端硬碟\260803_opencode")
SKILLS_DIR = WS_ROOT / ".agents" / "skills"
DOJO_DIR = WS_ROOT / "00_👑_霸丸總指揮官專用特區" / "PHANTOM_SOVEREIGN_DOJO_2.0"
OUT_HTML = DOJO_DIR / "dojo_skills_atlas.html"

DOMAINS: List[Dict[str, str]] = [
    {
        "id": "ORCHESTRATOR",
        "num": "01",
        "icon": "🧭",
        "name": "中樞調度與多代理協同",
        "en": "ORCHESTRATOR",
        "color": "#38bdf8",
        "desc": "跨雲／零成本大腦切換、多智能體蜂群派工、過河交接同步、萬能桌面操控與系統哨戒。",
    },
    {
        "id": "ZDR_GOVERNANCE",
        "num": "02",
        "icon": "🛡️",
        "name": "零殘留資安與查核門禁",
        "en": "ZDR_GOVERNANCE",
        "color": "#34d399",
        "desc": "ZDR 記憶體物理清零、50GB 顯存硬熔斷、AI 幻覺攔截、證據挖掘、隱私沙盒與交卷前合規審查。",
    },
    {
        "id": "EDGE_PHYSICS",
        "num": "03",
        "icon": "⚡",
        "name": "邊緣硬實時與具身物理",
        "en": "EDGE_PHYSICS",
        "color": "#fbbf24",
        "desc": "車載 CAN-FD / STM32 / Arduino 硬體在環、馬達 FOC、雲台追蹤、機器人控制與電池／散熱／抗震物理。",
    },
    {
        "id": "FACTORY_KNOWLEDGE",
        "num": "04",
        "icon": "🧠",
        "name": "自學演化與模組工廠",
        "en": "FACTORY_KNOWLEDGE",
        "color": "#c084fc",
        "desc": "把影片或文章提煉成新模組、24/7 夢境自學、rStar/RLVR 推理進化、四圖一表白皮書與自動化鑄模。",
    },
    {
        "id": "CAD_DIGITAL_TWIN",
        "num": "05",
        "icon": "📐",
        "name": "工程圖面與機構硬體",
        "en": "CAD_DIGITAL_TWIN",
        "color": "#fb923c",
        "desc": "AutoCAD 汽車線束拉線、圖塊 BOM 萃取、五階圖面智審、KiCad 電路、PCB 外殼、SolidWorks 與戰術 EDC。",
    },
    {
        "id": "HUD_PITCH_PROVOST",
        "num": "06",
        "icon": "🎬",
        "name": "影視劇院、商品台與簡報看板",
        "en": "HUD_PITCH_PROVOST",
        "color": "#f472b6",
        "desc": "3D 商品展示台 (67js)、1440P 好萊塢 Demo 影片、黑客松路演包裝、PPT 排版防爆與 7 吋戰情儀表板。",
    },
    {
        "id": "CROSS_PLATFORM_SYNC",
        "num": "07",
        "icon": "🔗",
        "name": "跨平台互通與同步守護",
        "en": "CROSS_PLATFORM_SYNC",
        "color": "#22d3ee",
        "desc": "OpenCode 與 Antigravity 雙平台握手、回執互查、佔用鎖、聯集併 handoff 與封印驗漂移（2026-12-11 大清算六架構之擴充，Rule 285）。",
    },
]

# Tuple format: (domain_id, zh_title, when_to_use, [trigger_phrases], is_starred)
CURATED: Dict[str, Tuple[str, str, str, List[str], bool]] = {
    # === 01 ORCHESTRATOR ===
    "4d-spatiotemporal-anchor": ("ORCHESTRATOR", "4D 時空總控錨點引擎", "需要跨多個模組對齊時間軸、座標系與全域任務拆解調度時。", ["4D時空總控", "跨模組對齊", "PG-MOD-4D-SPATIOTEMPORAL-ANCHOR"], False),
    "adversarial-swarm": ("ORCHESTRATOR", "紅藍軍多代理對抗蜂群", "需要派出一組紅軍找漏洞、藍軍修補防禦，對系統或賽題做高強度攻防壓測時。", ["紅藍軍對抗", "蜂群攻防壓測", "adversarial_swarm"], False),
    "agent-fullstack-nexus": ("ORCHESTRATOR", "全端代理一體化總裝中樞", "需要把前端網頁、後端 API 與底層代理串成一個完整可跑的 Fullstack 應用時。", ["全端代理總裝", "前後端串接", "PG-MOD-61"], False),
    "autonomous-commerce-node": ("ORCHESTRATOR", "自主電商與商務營運節點", "規劃自動化電商工作流、商品上架管線、報價或商務決策節點時。", ["電商自動化節點", "自主商務代理", "autonomous_commerce_node"], False),
    "byzantine-lattice-mesh": ("ORCHESTRATOR", "拜占庭容錯網格通訊網", "多節點／多代理協同時，防止單一節點當機或回傳錯誤拖垮整體決策時。", ["拜占庭容錯協同", "多節點防錯網格", "byzantine_lattice_mesh"], False),
    "commander-rest-autopilot": ("ORCHESTRATOR", "統帥休整自動巡航開關", "統帥準備休息或睡覺，想切換「休息自動巡航」或恢復「統帥親控模式」時。", ["統帥休息巡航", "切回親控模式", "commander-rest-autopilot"], True),
    "hybrid-token-swarm": ("ORCHESTRATOR", "雙軌代理與 Token 成本分流中樞", "任務量大、想把簡單雜事分流給免費／小模型、關鍵決策留給主力大腦省額度時。", ["Token成本分流", "雙軌代理省額度", "PG-MOD-26-TOKEN-SWARM"], False),
    "jimi-memory-sync": ("ORCHESTRATOR", "吉米天文台記憶對接同步", "外部 Gemini（吉米／小小米）記憶混亂、或賽事進度更新後要匯出最新現況包對接時。", ["對接吉米記憶", "更新吉米現況包", "回復吉米記憶"], True),
    "kk2049-super-individual-nexus": ("ORCHESTRATOR", "超級個體一人軍團中樞", "一人同時推進多場比賽或多個工程專案，需要排定優先順序與自動化分工時。", ["超級個體排程", "一人軍團分工", "PG-MOD-58"], False),
    "m115-sovereign-omni-aegis": ("ORCHESTRATOR", "M115 全域桌面防護與操控神盾", "需要安全操控本機桌面視窗、同時加上防誤觸與權限邊界保護時。", ["M115桌面操控", "安全桌面代理", "M115_Sovereign_Omni_Aegis"], False),
    "mod-76-local-sovereign-hub": ("ORCHESTRATOR", "本機 24/7 零計費常駐中樞", "需要在本機背景 24 小時零雲端費用維持狀態匯流排與待命調度時。", ["本機常駐中樞", "零計費背景調度", "PG-MOD-76"], False),
    "mod-agent-desktop-ax-core": ("ORCHESTRATOR", "免截圖無障礙樹桌面操控核心", "想讓 AI 直接讀取 Windows 視窗元件樹精準點擊按鈕（免截圖、極省 Token、極快）時。", ["免截圖操控桌面", "無障礙樹點擊視窗", "PG-MOD-80"], True),
    "mod-agentic-synthesizer": ("ORCHESTRATOR", "多代理結果彙整合成器", "多個子代理各自查完資料或寫完模組，需要收斂合併成一份無矛盾最終成果時。", ["多代理結果合併", "彙整子代理報告", "mod_agentic_synthesizer"], False),
    "mod-amd-rag-nexus-core": ("ORCHESTRATOR", "AMD 高速檢索增強 (RAG) 核心", "針對大型本地文件庫或技術手冊做高速關鍵段落檢索與問答時。", ["本地文件庫RAG檢索", "技術手冊問答", "mod_amd_rag_nexus_core"], False),
    "mod-commander-swarm-orchestrator": ("ORCHESTRATOR", "多智能體指揮官調度 ✕ 防算力空轉中樞", "同時派多個 AI 代理分工時，強制「本機優先省額度、重試超過 3 次自動煞車防死迴圈、33%/66% 中途抽檢」並攔截惡意提示詞注入時。", ["指揮官調度", "多智能體協同", "防算力空轉", "防提示詞注入", "PG-MOD-94"], True),
    "mod-cortensor-agentic-sdk": ("ORCHESTRATOR", "Cortensor 去中心化蜂群 SDK", "參加 Cortensor 賽事或需要相容 OpenAI SDK 的多節點共識推理與驗證時。", ["Cortensor蜂群", "多節點共識推理", "mod_cortensor_agentic_sdk"], False),
    "mod-cross-domain-synthesis-engine": ("ORCHESTRATOR", "跨領域知識嫁接合成引擎", "想把車規硬體、AI 演算法與商業展示跨界融合成獨特黑客松亮點方案時。", ["跨領域融合方案", "異業技術嫁接", "MOD_CROSS_DOMAIN_SYNTHESIS_ENGINE"], False),
    "mod-jarvis-desk-vision-mode": ("ORCHESTRATOR", "賈維斯桌面視覺助理模式", "需要結合螢幕畫面理解與即時語音／文字回饋，像賈維斯一樣輔助桌面作業時。", ["開啟賈維斯桌面模式", "螢幕視覺輔助", "MOD_JARVIS_DESK_VISION_MODE"], False),
    "mod-local-studio-suite": ("ORCHESTRATOR", "本地三合一工作站 ✕ 配音／本地大模型／遠端桌面接頭", "要真的把文字念成語音檔（商用未授權會硬擋）、要走本機大模型省雲端錢、或要從瀏覽器連到另一台電腦，三件事共用同一個入口與同一套 50GB 熔斷／ZDR 收執時。", ["本地配音", "聲音克隆", "本地大模型", "oMLX", "遠端桌面", "CrossDesk", "PG-MOD-95"], True),
    "mod-phantom-sovereign-apex-ss": ("ORCHESTRATOR", "全軍巔峰總裝指揮核心", "大型旗艦專案收尾，需要一次串聯多板塊模組做最高規格整合展示時。", ["旗艦總裝整合", "全軍巔峰聯動", "MOD_PHANTOM_SOVEREIGN_APEX_SS"], False),
    "mod-pipeline-dual-stream": ("ORCHESTRATOR", "雙流非同步張量管線調度器", "同時跑兩個快慢不同的任務流（例如快流即時控制＋慢流視覺分析）防卡頓時。", ["雙流非同步管線", "快慢雙軌解耦", "MOD_PIPELINE_DUAL_STREAM"], False),
    "mod_mozilla_otari_gateway": ("ORCHESTRATOR", "開源權重模型路由閘道 (Otari)", "需要在多個開源本地／免費雲端 LLM 之間依任務難度自動選模轉發時。", ["開源模型路由", "自動選模閘道", "mod_mozilla_otari_gateway"], False),
    "neural-feedback-synapse": ("ORCHESTRATOR", "神經閉環回饋修正樞紐", "執行長任務需要邊做邊根據輸出誤差即時微調下一步策略時。", ["閉環回饋修正", "動態誤差微調", "PG-MOD-NEURAL-FEEDBACK"], False),
    "neural_gravity_manifold": ("ORCHESTRATOR", "零塞車最短路徑流量路由器", "高併發多任務同時湧入，需要像導航避開塞車一樣把工作分派給最空閒算力節點時。", ["零塞車任務路由", "高併發負載分流", "neural_gravity_manifold"], False),
    "nexus-five-pillar-fusion": ("ORCHESTRATOR", "五大支柱全域融合總線", "需要把感知、推理、控制、安全、展示五大模組綁成一條標準流水線時。", ["五大支柱融合", "全鏈路五柱串聯", "PG-MOD-63"], False),
    "operation_sovereign_dominion": ("ORCHESTRATOR", "主權戰役全域作戰總綱", "啟動跨日大型黑客松會戰或多線並行專案戰役模式時。", ["啟動大型會戰模式", "多線戰役總調度", "operation_sovereign_dominion"], False),
    "pawn-sync": ("ORCHESTRATOR", "過河卒子雙端原子同步", "每天收工或階段完成時，把本機成果、四大總帳與 handoff.md 零遺失同步回 G 槽母庫時。", ["過河", "同步母庫", "收工交接"], True),
    "pg-autonomous-organism": ("ORCHESTRATOR", "異質混合代理有機體總裝", "需要多個不同專長的小模型輪流接棒（時分複用）省顯存完成複雜任務時。", ["異質模型接棒", "省顯存輪流推論", "pg-autonomous-organism"], False),
    "pg-dual-brain-arbiter": ("ORCHESTRATOR", "本機雙大腦顯存互斥仲裁器", "Rust 高速微內核與 Ollama 本地大模型同時要用 GPU，需要自動協調顯存不互搶時。", ["雙大腦顯存仲裁", "Rust與Ollama顯存切換", "PG-MOD-26-ARBITER"], True),
    "pg-global-macro-integration": ("ORCHESTRATOR", "全域巨觀系統整合器", "檢查各子系統之間的介面格式是否一致、做全專案級別串聯測試時。", ["全域介面整合測試", "跨子系統串聯", "global_macro_integration"], False),
    "pg-master-sovereign-project": ("ORCHESTRATOR", "主權母專案總控模板", "開立全新旗艦級母專案，需要直接套用最高標準目錄與治理規範時。", ["建立旗艦母專案", "套用主權專案母版", "master_sovereign_project"], False),
    "pg-mod-42-tri-brain-fusion": ("ORCHESTRATOR", "三腦融合自適應神經總線", "需要把「Rust 微內核 ＋ 本機 Ollama ＋ 免費雲端大腦」三者串成無縫協同管線時。", ["啟動三腦融合", "Rust加Ollama加雲端協同", "PG-MOD-42"], True),
    "pg-mod-44-zero-cost-token-router": ("ORCHESTRATOR", "零成本 Token 算力瀑布路由器", "優先榨乾 $0 免費算力（Groq / 免費雲端 / 本機 Ollama），鎖死付費 API 防超支時。", ["零成本算力路由", "免費大腦瀑布切換", "PG-MOD-44-ROUTER"], True),
    "pg-mod-78-zero-touch-auto-healer": ("ORCHESTRATOR", "零人工急診自動自癒引擎", "背景服務、腳本或管線半夜報錯卡住，希望系統自動診斷重啟修復免叫醒統帥時。", ["自動排錯自癒", "服務異常自動修復", "PG-MOD-78"], False),
    "phantom-ss-nexus-genesis": ("ORCHESTRATOR", "SS 級核心中樞創世啟動器", "初始化新工作區或重建核心中樞連線配置時。", ["初始化SS中樞", "重建中樞連線", "phantom_ss_nexus_genesis"], False),
    "phantom-unified-grid-core": ("ORCHESTRATOR", "PHANToM 統一網格核心匯流排", "查詢或調度全軍統一模組匯流排與核心服務狀態時。", ["檢查統一網格核心", "全域匯流排狀態", "phantom_unified_grid_core"], False),
    "phantom_omni_hand": ("ORCHESTRATOR", "萬能操控之手 (L1~L4 外部軟體橋)", "要讓 AI 直接伸手操控外部軟體（AutoCAD、瀏覽器、CLI、Socket/COM 硬體或 GUI 視窗）時。", ["啟動萬能操控之手", "AI操控外部軟體", "phantom_omni_hand"], True),
    "quantum-router": ("ORCHESTRATOR", "跨雲多智能體動態負載路由器", "某個免費雲端節點限流或變慢，需要 50ms 內自動切換備援推理節點時。", ["跨雲備援路由", "自動避開限流節點", "quantum_router"], False),
    "singularity-ax-nerve-bridge": ("ORCHESTRATOR", "無障礙神經橋接器 (AX Bridge)", "連接系統底層 UI Automation 事件與代理決策迴路做即時桌面自動化時。", ["桌面UI事件橋接", "AX神經橋", "PG-MOD-50-AX"], False),
    "sovereign-ai-autonomy": ("ORCHESTRATOR", "主權 AI 自主決策核心", "授權代理在安全邊界內自己拆步驟、跑測試、修小錯直到完成目標時。", ["自主拆步執行到底", "主權自主模式", "PG-MOD-40-AUTONOMY"], False),
    "sovereign-cns-charter-bootloader": ("ORCHESTRATOR", "中樞憲法開機引導器 (Bootloader)", "新視窗剛開啟、需要檢查 AGENTS.md 輕載行數、Symlink 與憲法門禁是否完好時。", ["執行開機憲法健檢", "檢查大腦輕載狀態", "PG-MOD-00"], False),
    "sovereign-ssot-crossing": ("ORCHESTRATOR", "三端 SSOT 唯一真理過河引擎", "需要核對 Worktree、G 槽雲端母庫與本機 SSOT 三端雜湊是否 100% 一致無腦裂時。", ["核對三端SSOT一致", "三端無腦裂過河", "PG-MOD-43-SSOT"], True),
    "state-queue-daemon": ("ORCHESTRATOR", "全域狀態佇列常駐守護進程", "管理 `:9091` 戰情佇列、背景訊息派發與跨程序狀態同步時。", ["檢查狀態佇列服務", "啟動9091背景佇列", "state_queue_daemon"], False),
    "super-autonomous-agent": ("ORCHESTRATOR", "超級自主長程任務代理", "面對跨多檔案、多步驟的大型複雜工程，需要代理自動規劃、驗證並收尾時。", ["啟動長程自主代理", "大型任務自動收尾", "super_autonomous_agent"], False),
    "synapse_quantum_entanglement": ("ORCHESTRATOR", "百級邊緣代理零延遲同步引擎", "需要主代理與大量邊緣小代理保持 100% 狀態同步、不漏接訊息時。", ["多代理狀態同步", "邊緣代理群組協同", "synapse_quantum_entanglement"], False),
    "tri-brain-nexus": ("ORCHESTRATOR", "三腦協同決策中樞 (Tri-Brain)", "需要同時結合「快邏輯＋深推理＋本地執行」三種能力解複雜工程題時。", ["三腦聯合解題", "Tri-Brain協同", "tri_brain_nexus"], False),

    # === 02 ZDR_GOVERNANCE ===
    "agent-vigil-guard": ("ZDR_GOVERNANCE", "AI 行為邊界與防無限迴圈看門狗", "擔心 AI 代理卡進死迴圈狂燒額度、或越權修改不該動的系統檔案時。", ["開啟防失控看門狗", "限制代理修改範圍", "PG-MOD-20-VIGIL"], False),
    "certification-artifact-generator": ("ZDR_GOVERNANCE", "車規／航太認證證據包生成器", "需要為模組產出 ISO 26262 ASIL-D 或 DO-254 安全合規表格與審查佐證文件時。", ["產出車規認證文件", "生成ASIL-D佐證包", "certification_artifact_generator"], False),
    "chrono_predictive_shield": ("ZDR_GOVERNANCE", "前 50ms 異常預判與光速回溯盾", "高風險操作或壓測時，在系統崩潰前提前預警並瞬間退回上一個乾淨狀態點時。", ["開啟異常預判回溯", "崩潰前自動回滾", "chrono_predictive_shield"], False),
    "gate-before-ship": ("ZDR_GOVERNANCE", "賽事與專案交卷前終極門禁審查", "黑客松要按 Submit 交件前、或正式交付客戶前，做最後一關全自動合規防呆檢查時。", ["交卷前門禁檢查", "跑Gate-Before-Ship", "檢查比賽合規"], True),
    "lattice-crypto-guard": ("ZDR_GOVERNANCE", "後量子密碼加密與憑證護衛", "需要保護 API Key、機密設定檔或敏感商業資料不被外洩或破解時。", ["機密檔案後量子加密", "憑證安全保護", "PG-MOD-22-LATTICE"], False),
    "mod-ai-hallucination-guard-v3-ss": ("ZDR_GOVERNANCE", "零 LLM 確定性防 AI 幻覺守衛", "撰寫重要報告、投融資數據或查核 AI 回答，強制「數字必查、來源必驗、不知就說不知」時。", ["檢查有無AI幻覺", "核對報告數字與來源", "PG-MOD-88"], True),
    "mod-c1-ui-telemetry-bridge": ("ZDR_GOVERNANCE", "戰情 UI 顯存與系統遙測橋接", "想把 GPU 顯存水位、溫度與健康燈號即時送到前端戰情看板顯示時。", ["串接顯存遙測看板", "UI即時硬體監控", "MOD_C1_UI_TELEMETRY_BRIDGE"], False),
    "mod-factpulse-evidence": ("ZDR_GOVERNANCE", "FactPulse 高速證據挖掘與溯源引擎", "需要針對一篇文章或論點，快速從多來源挖出支持／反對證據並標註可信度時。", ["挖掘事實證據", "主張來源查核", "FactPulse", "PG-MOD-91"], True),
    "mod-governance-zdr": ("ZDR_GOVERNANCE", "零殘留防衛與 Git 審計驗收閘道", "任務結束要確認暫存區 0.00 MB 零殘留、並留下不可竄改 Git / WORM 審計收執時。", ["執行ZDR零殘留審計", "簽發WORM收執", "MOD_GOVERNANCE_ZDR"], False),
    "mod-hw-interceptor": ("ZDR_GOVERNANCE", "硬體指令安全攔截器", "在指令真正送到實體馬達、CAN 總線或外部設備前，先攔截超限危險訊號時。", ["開啟硬體危險指令攔截", "硬體輸出安全閥", "PG-MOD-HW-INTERCEPTOR"], False),
    "mod-llm-fingerprint-classifier": ("ZDR_GOVERNANCE", "大模型指紋辨識分類器", "比賽（如 Kaggle Name That LLM）或資安審查需要辨識一段文字是由哪家 AI 模型生成時。", ["辨識文字是哪個LLM寫的", "模型指紋分析", "MOD_LLM_FINGERPRINT_CLASSIFIER"], False),
    "mod-proof-distiller-tcb-gate": ("ZDR_GOVERNANCE", "去黑箱證明壓縮與型別合約閘門", "審查複雜演算法或數學推導，要求壓縮成 3 盒精簡邏輯並驗證無循環漏洞時。", ["壓縮驗證邏輯證明", "去黑箱型別合約檢查", "PG-MOD-87"], False),
    "mod-splunk-telemetry-bridge": ("ZDR_GOVERNANCE", "企業級日誌與異常告警橋接", "需要將系統運行日誌結構化匯出、分析錯誤趨勢或串接告警看板時。", ["分析系統告警日誌", "結構化遙測匯出", "MOD_SPLUNK_TELEMETRY_BRIDGE"], False),
    "mod-telemetry-vram-guard": ("ZDR_GOVERNANCE", "50GB 顯存硬熔斷守衛", "跑大模型、3D 渲染或壓測前掛載，確保顯存超過 48GB 自動降載、碰 50GB 立即斷電保護時。", ["開啟50GB顯存守衛", "監控GPU顯存防爆", "MOD_TELEMETRY_VRAM_GUARD"], True),
    "mod-verifivault-wasm": ("ZDR_GOVERNANCE", "VerifiVault 瀏覽器零依賴隱私沙盒", "在網頁前端直接幫使用者遮罩個資（PII：姓名／電話／金鑰），資料不出瀏覽器保隱私時。", ["網頁前端個資遮罩", "WASM隱私沙盒", "VerifiVault", "PG-MOD-90"], True),
    "mod_75_lint_and_schema_auditor": ("ZDR_GOVERNANCE", "程式碼語法與影音規格自動稽核員", "寫完 Python 模組或產出影片腳本後，自動掃描語法錯誤、亂碼與結構缺失時。", ["自動掃描語法與規格", "跑AST程式碼健檢", "MOD_75_AUDITOR"], False),
    "pg-anti-blind-acceptance": ("ZDR_GOVERNANCE", "外部素材「不照單全收」嚴審技能", "統帥貼入外部 AI 產出的腳本、文章或程式碼，要求小米先抓蟲、防撞號、修好再共接時。", ["不照單全收先審查", "幫我審核外部貼文代碼", "pg-anti-blind-acceptance"], True),
    "pg-mod-77-role-gate-sentinel": ("ZDR_GOVERNANCE", "多代理角色權限鎖死哨兵", "限制不同子代理只能用被授權的工具（例如唯讀研究員禁止改檔），防止越權誤刪時。", ["鎖定子代理工具權限", "角色權限門禁", "PG-MOD-77"], False),
    "pg-mod-ai-provenance-gate": ("ZDR_GOVERNANCE", "AI 產物血統溯源與防偽閘門", "需要證明某份程式碼、圖片或報告的生成來源與雜湊時間戳記未被竄改時。", ["建立產物血統溯源", "防偽雜湊簽章", "PG-MOD-AI-PROVENANCE-GATE"], False),
    "pg-telemetry-dashboard": ("ZDR_GOVERNANCE", "輕量化系統遙測與顯存監控面板", "想用極低資源消耗即時查看目前 CPU、RAM、VRAM 水位與熔斷狀態時。", ["查看系統顯存遙測", "開啟輕量監控面板", "PG-MOD-47"], False),
    "puf-trust-engine": ("ZDR_GOVERNANCE", "硬體物理不可複製指紋 (PUF) 防拆引擎", "車規 ECU 或實體硬體產品需要綁定晶片唯一物理指紋、遭拆機即自動清零金鑰時。", ["硬體防拆金鑰保護", "晶片PUF信任根", "PG-MOD-PUF-TRUST"], False),
    "rust-zero-copy-llm": ("ZDR_GOVERNANCE", "Rust 零拷貝記憶體安全推論底座", "需要極速讀取模型權重又不留多餘記憶體複本、跑完瞬間清零防殘留時。", ["Rust零拷貝安全推論", "無殘留記憶體載入", "rust_zero_copy_llm"], False),
    "stateless-anti-overload-guard": ("ZDR_GOVERNANCE", "無狀態防過載流量閘門", "防止短時間大量請求灌爆本機服務或 API，自動排隊削峰填谷時。", ["開啟防過載保護", "API流量削峰限流", "PG-MOD-49"], False),
    "zdr-pre-distiller": ("ZDR_GOVERNANCE", "清零前無個資經驗萃取器 (Pre-ZDR)", "在把暫存資料物理清零銷毀前，先抽取出不含機密個資的「純技術規則與踩坑經驗」留存時。", ["清零前萃取技術規則", "Pre-ZDR脫敏蒸餾", "zdr-pre-distiller"], False),
    "zdr-v2": ("ZDR_GOVERNANCE", "硬體級隔離沙盒與零殘留銷毀 2.0", "執行來路不明的外部測試腳本，要求完全隔離並在結束後執行 3-Pass 物理覆寫清零時。", ["隔離沙盒跑完清零", "執行ZDR 2.0物理銷毀", "zdr_v2"], True),
    "zero_day_cloak": ("ZDR_GOVERNANCE", "智財數位浮水印與防逆向隱形斗篷", "公開發佈參賽代碼或作品前，植入隱形 SHA-256 著作權浮水印並保護核心機密邏輯時。", ["植入作品數位浮水印", "代碼防逆向保護", "zero_day_cloak"], False),

    # === 03 EDGE_PHYSICS ===
    "arduino-can-bridge": ("EDGE_PHYSICS", "Arduino 0~5V 類比與 CAN 雙模硬體橋", "要把實體旋鈕／感測器（0~5V 類比訊號）透過 Arduino 轉成車用 CAN 訊號做實機測試時。", ["啟動Arduino轉CAN橋接", "5V感測器接CAN總線", "arduino_can_bridge"], True),
    "certified-chassis-ecu": ("EDGE_PHYSICS", "車規認證底盤域控制器 (Chassis ECU)", "模擬或開發轉向、煞車、差速鎖等底盤控制器的 ASIL-D 安全控制邏輯時。", ["底盤ECU控制模擬", "差速與轉向安全邏輯", "certified_chassis_ecu"], False),
    "cosmos-physical-sandbox": ("EDGE_PHYSICS", "Cosmos 物理世界自對弈模擬沙盒", "在不上實車／實機的情況下，先在虛擬物理沙盒裡模擬重力、摩擦與碰撞反應時。", ["啟動物理碰撞沙盒", "虛擬物理環境壓測", "PG-MOD-17-COSMOS"], False),
    "embodied-synapse-engine": ("EDGE_PHYSICS", "具身神經脊髓反射控制引擎", "機器人或車載控制需要微秒級（<=1.85us）超高速反射避障與力控穩定時。", ["具身脊髓反射控制", "微秒級即時力控", "embodied_synapse_engine"], True),
    "fde-hybrid-qnx-nexus": ("EDGE_PHYSICS", "車載 QNX 即時系統混合橋接中樞", "設計車規 QNX 硬即時系統與高算力 AI 晶片之間的雙系統安全通訊架構時。", ["QNX車規系統橋接", "車載雙系統通訊", "PG-MOD-57"], False),
    "flagship-drive-by-wire-ccu": ("EDGE_PHYSICS", "線控底盤中央控制單元 (Drive-by-Wire)", "開發線控轉向／線控煞車（Steer/Brake-by-Wire）的多通道冗餘表決架構時。", ["線控底盤控制模擬", "Drive-by-Wire冗餘架構", "flagship_drive_by_wire_ccu"], False),
    "hil-tribrain-mcp-v2": ("EDGE_PHYSICS", "硬體在環 (HIL) 三腦 MCP 測試台", "讓 AI 透過 MCP 直接下指令給硬體測試台、讀取示波／感測數據並自動跑完驗證時。", ["啟動HIL自動測試台", "AI控制硬體在環測試", "PG-MOD-60"], False),
    "humanoid-diffusion-policy": ("EDGE_PHYSICS", "人形機器人擴散動作策略引擎", "規劃雙足／雙臂機器人平滑自然的抓取、搬運或全身協調動作軌跡時。", ["生成機器人抓取軌跡", "人形動作擴散策略", "humanoid_diffusion_policy"], False),
    "humanoid-safety-cage": ("EDGE_PHYSICS", "機器人關節力矩與防撞安全籠", "限制機械手臂或機器人的最大出力、速度與活動範圍，防止打傷人或撞壞設備時。", ["設定機械臂安全圍籬", "關節出力上限保護", "humanoid_safety_cage"], False),
    "m112-bilateral-force-safety-fuse": ("EDGE_PHYSICS", "雙邊力回饋過載安全保險絲", "主從式遙操作或雙臂夾持作業時，遇到異常阻力瞬間切斷出力防止夾碎物體時。", ["雙臂力控過載保護", "夾持阻力安全熔斷", "M112力控保險絲"], False),
    "m116-autonomous-visual-servo-gimbal-hil": ("EDGE_PHYSICS", "M116 視覺伺服雲台自動追蹤 HIL", "攝影機看到目標偏移後，即時算出角度控制雙軸雲台平滑鎖定目標中心時。", ["視覺雲台自動追焦", "M116雲台HIL測試", "視覺伺服追蹤"], False),
    "mod-39-wam-physics": ("EDGE_PHYSICS", "WAM 世界動作模型（50步超前物理推演）", "機器人或車輛行動前，先在腦中超前推演未來 50 步會不會撞牆或打滑時。", ["50步超前防撞推演", "啟動WAM世界動作模型", "PG-MOD-39"], True),
    "mod-4d-spatial-anchor": ("EDGE_PHYSICS", "4D 空間幾何與多視角定位算子", "融合多顆鏡頭或感測器畫面，精準算出物體在三維空間的位置與移動速度時。", ["多視角3D空間定位", "對極幾何空間校正", "MOD_4D_SPATIAL_ANCHOR"], False),
    "mod-atmos-phys-field": ("EDGE_PHYSICS", "4D 大氣風雨霧多物理場模擬器", "測試無人機、自動駕駛或戶外設備在強風、暴雨、濃霧環境下的感測衰減與穩定度時。", ["強風暴雨環境模擬", "惡劣天氣物理場壓測", "PG-MOD-38"], False),
    "mod-edge-ncnn-vision-stream": ("EDGE_PHYSICS", "樹莓派／邊緣高速視覺追蹤流 (NCNN)", "在樹莓派 Pi5 或低功耗邊緣板上跑高速物件偵測，防框體閃爍並連動 Arduino 雲台時。", ["樹莓派高速視覺追蹤", "NCNN邊緣物件偵測", "雲台防抖追蹤", "PG-MOD-89"], True),
    "mod-env-chassis-bus": ("EDGE_PHYSICS", "自然環境場 ✕ 車輛底盤聯合壓測總線", "同時模擬路面濕滑／側風環境與車輛底盤 CAN 總線反應做端到端聯合測試時。", ["環境與底盤聯合壓測", "濕滑路面底盤模擬", "MOD_ENV_CHASSIS_BUS"], False),
    "mod-fused-kernel-core": ("EDGE_PHYSICS", "底層算子融合極速微內核", "需要把多個連續數學運算合併成單一微秒級算子，消除記憶體讀寫延遲時。", ["算子融合極速化", "微秒級內核加速", "MOD_FUSED_KERNEL_CORE"], False),
    "mod-masyaf-execution-counter": ("EDGE_PHYSICS", "4D 運動學關節解耦與繩索張力物理算子", "模擬複雜角色動作、繩索擺盪張力（XPBD）或落地衝擊波物理特效時。", ["繩索張力與運動學模擬", "XPBD物理衝擊計算", "PG-MOD-85"], False),
    "mod-opto-electro-coupling": ("EDGE_PHYSICS", "光電耦合感測與訊號轉換模擬", "分析光學感測器、光耦隔離電路或高速光通訊的電氣響應與抗干擾特性時。", ["光耦隔離訊號分析", "光電感測耦合模擬", "PG-MOD-37-OPTO"], False),
    "mod-quantum-circuit-compiler": ("EDGE_PHYSICS", "量子線路編譯與最佳化引擎", "參加 Google Quantum AI 等量子運算比賽，需要編譯量子閘線路、降噪或模擬量子態時。", ["編譯最佳化量子線路", "Google量子賽題模擬", "MOD_QUANTUM_CIRCUIT_COMPILER"], True),
    "mod-stm32-hil-bridge": ("EDGE_PHYSICS", "STM32 微控制器硬體在環橋接器", "連接電腦與實體 STM32 開發板，收發 UART/CAN/ADC 訊號做韌體實機聯調時。", ["連接STM32實機測試", "STM32韌體HIL聯調", "MOD_STM32_HIL_BRIDGE"], True),
    "mod-terrain-flora-dyn": ("EDGE_PHYSICS", "地形起伏與植被風擺動態物理引擎", "模擬越野地形高低落差、草木隨風擺動與地面接觸力學反應時。", ["越野地形與風擺模擬", "地表力學動態場", "MOD_TERRAIN_FLORA_DYN"], False),
    "mod_global_no1_supremacy": ("EDGE_PHYSICS", "MuJoCo 1000Hz 具身物理 ✕ Z3 形式安全證明", "需要跑 1000Hz 高頻物理模擬，並用 Z3 數學定理證明控制器「絕對不會越界失控」時。", ["MuJoCo高頻物理加Z3證明", "控制器數學安全證明", "mod_global_no1_supremacy"], False),
    "mod_vehicle_interface": ("EDGE_PHYSICS", "車規 CAN-FD 64B ✕ MCU ADC 硬體介面核心", "處理車載 CAN-FD 64-Byte 高速封包解碼、SOME/IP 通訊或 10-bit ADC 訊號採集時。", ["解析車載CAN-FD封包", "車用MCU訊號介面", "mod_vehicle_interface"], True),
    "pg-embodied-world-model": ("EDGE_PHYSICS", "具身物理世界狀態預測模型", "讓機器人理解周遭物體慣性與因果關係，預測推擠或移動後的環境變化時。", ["具身世界狀態預測", "物體互動慣性推演", "embodied_world_model"], False),
    "pg-mod-40-ternary-kernel": ("EDGE_PHYSICS", "BitNet 1.58-bit 純整數加法微內核", "在沒有高階顯卡的邊緣裝置上，用 {-1, 0, +1} 純整數加法跑超省電微秒級推論時。", ["BitNet三元極速推論", "零乘法省電微內核", "PG-MOD-40-TERNARY"], False),
    "pg-mod-44-neural-hardening": ("EDGE_PHYSICS", "車規神經網路抗干擾強化與零拷貝 SHM", "為車載 AI 加上共享記憶體零拷貝通訊、顯存緩衝氣囊與電磁／位元翻轉抗干擾保護時。", ["車規AI抗干擾強化", "零拷貝SHM神經強化", "PG-MOD-44-HARDENING"], False),
    "pg-mod-45-vehicle-interface": ("EDGE_PHYSICS", "實車 CAN-FD ✕ gPTP 時間同步通訊總成", "對接實車 EPS 電子轉向、差速器或車載網路，要求嚴格時間同步與看門狗保護時。", ["實車EPS與CAN-FD對接", "車載時間同步介面", "PG-MOD-45"], False),
    "pg-mod-physical-foundation": ("EDGE_PHYSICS", "實體硬體訊號接入基礎底座", "統一管理各類外部感測器輸入濾波、防呆限幅與物理單位換算時。", ["感測器輸入濾波底座", "物理訊號標準化接入", "PG-MOD-PHYSICAL-FOUNDATION"], False),
    "pg-spatial-vision-eye": ("EDGE_PHYSICS", "空間立體視覺深度感知之眼", "從雙目或單目畫面估算障礙物距離、空間深度與可行走安全走廊時。", ["估算畫面空間深度", "立體視覺障礙物測距", "spatial_vision_eye"], False),
    "pg-sram-int8-attention": ("EDGE_PHYSICS", "SRAM INT8 量化注意力加速算子", "將 Transformer 注意力機制壓進晶片快取（SRAM）以 INT8 執行，大幅降低延遲與功耗時。", ["INT8量化注意力加速", "SRAM快取極速推論", "PG_SRAM_INT8_ATTENTION"], False),
    "pg-twin-virtual-dyno": ("EDGE_PHYSICS", "數位孿生虛擬馬力機 (Virtual Dyno)", "在電腦上模擬馬達／引擎轉速、扭力曲線、負載變化與傳動效率，免上實體馬力機先調參時。", ["跑虛擬馬力機扭力測試", "動力曲線模擬調校", "pg_twin_virtual_dyno"], True),
    "phys-bms-engine": ("EDGE_PHYSICS", "電池管理系統 (BMS) 電化學與防壓降引擎", "分析鋰電池組瞬間大電流放電壓降（Voltage Sag）、SOC 電量估算與過溫保護時。", ["電池壓降與BMS模擬", "大電流放電安全分析", "PG-MOD-PHYS-BMS"], True),
    "physical-actuated-autonomy": ("EDGE_PHYSICS", "具身致動器自適應控制引擎", "馬達或致動器因負載改變、磨損出現誤差，需要線上自動補償力矩保持精準到位時。", ["致動器負載自動補償", "馬達精準到位自適應", "physical_actuated_autonomy"], False),
    "physical-quad-titan": ("EDGE_PHYSICS", "四維物理力電熱震耦合引擎", "一個硬體同時承受「電流＋發熱＋震動＋機械應力」，需要綜合評估會不會燒毀或斷裂時。", ["力電熱震四合一模擬", "多重物理極限評估", "physical_quad_titan"], False),
    "physical-world-vjepa": ("EDGE_PHYSICS", "V-JEPA 視覺潛空間物理預測沙盒", "從連續影片畫面直接預測物體接下來的運動方向與遮擋後位置時。", ["影片物理軌跡預測", "V-JEPA視覺因果推演", "PG-MOD-14-PHYS2"], False),
    "pmsm-motor-foc-engine": ("EDGE_PHYSICS", "永磁同步馬達 (PMSM) FOC 向量控制引擎", "設計或調校無刷／永磁同步馬達的 Id/Iq 電流環、SVPWM 波形與平順轉矩控制時。", ["調校馬達FOC向量控制", "PMSM轉矩與SVPWM模擬", "pmsm_motor_foc_engine"], True),
    "pose-prior-control-engine": ("EDGE_PHYSICS", "人體／機械姿態先驗防扭曲控制器", "限制多關節機構或數位角色只在合理自然的關節角度內運動，防止反折扭曲時。", ["關節合理姿態約束", "防姿態反折扭曲", "PG-MOD-37-POSE"], False),
    "real-hardware-hil": ("EDGE_PHYSICS", "真實硬體迴路 (Real-HIL) 閉環測試核心", "把寫好的控制程式直接接上真實硬體板卡做毫秒級閉環耐受度測試時。", ["真實硬體閉環壓測", "Real-HIL實機驗收", "PG-MOD-43-HIL"], False),
    "robotics-ecosystem-2049": ("EDGE_PHYSICS", "次世代機器人生態通訊與任務協同底座", "整合多台異質機器人（輪式、履帶、機械臂）共用感測地圖與協同搬運作業時。", ["多機器人協同作業", "機器人生態底座", "PG-MOD-62"], False),
    "rust-spinal-foc-firmware": ("EDGE_PHYSICS", "Rust 無作業系統硬實時馬達韌體核心", "撰寫零記憶體配置（no_std）、絕不當機的車規／工業馬達底層 Rust 控制韌體時。", ["撰寫Rust馬達控制韌體", "no_std硬實時FOC韌體", "rust_spinal_foc_firmware"], False),
    "sensor-cosmos-dream": ("EDGE_PHYSICS", "多感測器異常情境合成訓練場", "自動生成濃霧眩光、感測器掉幀、雜訊干擾等極端測試數據來訓練控制器抗壓性時。", ["合成極端感測器故障數據", "感測器抗干擾訓練", "sensor_cosmos_dream"], False),
    "tensor_vortex": ("EDGE_PHYSICS", "CUDA / TensorRT 硬體零拷貝張量加速算子", "在本機 NVIDIA GPU 上壓榨極限推論速度（<5ms）並嚴控顯存低於 85% 安全線時。", ["GPU零拷貝極速推論", "TensorRT張量加速", "tensor_vortex"], False),
    "thermal-loop-engine": ("EDGE_PHYSICS", "全域熱流與液冷／風冷散熱迴路引擎", "計算控制器外殼、電池包或伺服器的發熱溫升，評估散熱片與冷卻流道夠不夠力時。", ["評估外殼與電路散熱溫升", "散熱迴路熱流模擬", "PG-MOD-THERMAL-LOOP"], True),
    "thermal-radiation-shield": ("EDGE_PHYSICS", "戶外展台與機櫃被動輻射散熱優化引擎", "戶外太陽直射設備、戰術箱體或資料中心機櫃，設計免耗電被動降溫隔熱方案時。", ["戶外設備防曬被動散熱", "機櫃隔熱輻射降溫", "PG-MOD-21-THERMAL"], False),
    "turbo-vla-edge": ("EDGE_PHYSICS", "邊緣端視覺-語言-動作 (VLA) 極速推論引擎", "讓機器人看懂攝影機畫面＋聽懂人話指令，直接在邊緣端輸出控制動作時。", ["邊緣VLA看圖聽令動作", "機器人視覺語言控制", "PG-MOD-16-TURBO"], False),
    "vehicle-can-emc-hil": ("EDGE_PHYSICS", "車規 CAN 總線電磁干擾 (EMC) 與故障注入測試", "模擬實車點火突波、電磁干擾、CAN Bus-Off 斷線重連，驗證控制器不會死機時。", ["車用CAN電磁干擾測試", "Bus-Off斷線自癒壓測", "PG-MOD-46-EMC"], True),
    "vibra-fatigue-engine": ("EDGE_PHYSICS", "多軸共振分析與車規震動金屬疲勞引擎", "車載支架、PCB 外殼或接頭長期顛簸震動，用 Miner 累積疲勞公式算會不會震斷鬆脫時。", ["計算車載震動疲勞壽命", "結構共振斷裂評估", "PG-MOD-VIBRA-FATIGUE"], True),

    # === 04 FACTORY_KNOWLEDGE ===
    "adversarial-dreaming-engine": ("FACTORY_KNOWLEDGE", "夜間對抗夢境反脆弱推演引擎", "利用閒置時間自動想像各種刁鑽邊界錯誤案例，提前幫模組打好防坑疫苗時。", ["啟動對抗夢境推演", "自動生成邊界防坑測試", "adversarial_dreaming_engine"], False),
    "antigravity-self-learning-core": ("FACTORY_KNOWLEDGE", "小米 ✕ 幾米 4.0 雙核自學進化心智", "統帥糾正過一次習慣或踩過一次新坑，要求系統永久記住並固化成免疫規則不再犯時。", ["把這次經驗固化自學", "更新雙核自學記憶", "antigravity-self-learning-core"], True),
    "autonomous-self-play-evolver": ("FACTORY_KNOWLEDGE", "自主左右互搏與驗證器演化引擎", "沒有現成標準答案題庫時，讓 AI 自己出題、自己解題、用程式驗證器打分持續變強時。", ["啟動左右互搏自學", "無標註自主出題演化", "PG-MOD-29-SELF-EVOLVE"], False),
    "autonomous-tool-genesis": ("FACTORY_KNOWLEDGE", "新工具自動鍛造與封裝引擎", "遇到現有工具庫沒有的新格式或新任務，讓 AI 當場寫出專用小工具並通過測試納編時。", ["自動鍛造專用新工具", "缺工具當場造工具", "PG-MOD-66"], False),
    "knowledge-ingestion-pipeline": ("FACTORY_KNOWLEDGE", "外部論文／文章知識吞吐消化管線", "丟入一篇長論文、技術網頁或官方開發文件，自動拆解重點並轉成標準規格書時。", ["消化這篇技術文件", "外部知識轉規格書", "knowledge-ingestion-pipeline"], True),
    "lora-hot-swap-engine": ("FACTORY_KNOWLEDGE", "LoRA 專業技能權重毫秒級熱插拔引擎", "同一個基礎本地模型，根據任務秒切「寫程式 LoRA／審圖 LoRA／翻譯 LoRA」免重載大模型時。", ["切換專業LoRA權重", "LoRA毫秒熱插拔", "lora_hot_swap_engine"], False),
    "mod-41-rlvr-reasoner": ("FACTORY_KNOWLEDGE", "RLVR 可驗證獎勵深度推理引擎", "解高難度數學、演算法或邏輯賽題（如 ARC-AGI / 程式競賽），每步都用驗證器確認才往下推時。", ["啟動RLVR可驗證推理", "高難度邏輯驗證解題", "PG-MOD-41"], True),
    "mod-arc-prize-agi3-engine": ("FACTORY_KNOWLEDGE", "ARC-AGI 抽象圖形規律推理解題引擎", "挑戰 Kaggle ARC Prize 等抽象視覺方格規律推理賽題、自動搜尋變換規則程式時。", ["解ARC抽象圖形賽題", "搜尋圖形規律規則", "MOD_ARC_PRIZE_AGI3_ENGINE"], False),
    "mod-cognitive-evolution-40": ("FACTORY_KNOWLEDGE", "24/7 終身學習與認知演化引擎 (MOD-40)", "統籌每日踩坑紀錄、蒸餾知識與推理樹經驗，讓系統越用越聰明時。", ["執行認知演化總結", "檢視終身學習進度", "mod_cognitive_evolution_40"], False),
    "mod-cognitive-lingua-evolver": ("FACTORY_KNOWLEDGE", "雙語專業術語與表達風格塑型器", "自動學習統帥偏好的工程白話表達方式，或把生硬英文術語轉譯成精準台灣工程慣用語時。", ["轉成台灣工程白話", "優化專業術語表達", "PG-MOD-81"], False),
    "mod-pure-rl-adversarial-swarm": ("FACTORY_KNOWLEDGE", "純強化學習 (Pure-RL) 突防演化場", "不靠人工範例，純靠勝負獎勵訊號在沙盒裡高速演化出最佳破局策略時。", ["純RL策略演化訓練", "沙盒強化學習破局", "mod_pure_rl_adversarial_swarm"], False),
    "mod-spec-first-generator": ("FACTORY_KNOWLEDGE", "「四圖一表」架構白皮書自動生成器", "開寫任何新模組或賽題前，先一鍵產出「拓撲圖、時序圖、狀態圖、安全圖＋防禦資源表」骨架時。", ["生成四圖一表白皮書", "先畫架構圖再寫程式", "MOD_SPEC_FIRST_GENERATOR"], True),
    "module-evolution": ("FACTORY_KNOWLEDGE", "舊模組一鍵升格 V3-SS 進化工廠", "手邊有一個早期寫的普通腳本或小模組，想幫它補齊 50GB 熔斷、壓測、白皮書升格成 SS 級神兵時。", ["把這個舊模組升格V3-SS", "模組進化升級", "module-evolution"], True),
    "pg-mod-43-lora-engine": ("FACTORY_KNOWLEDGE", "Ollama 專屬神經外掛與權重轉譯引擎", "將訓練好的微調權重打包掛進本機 Ollama 模型庫隨時呼叫時。", ["打包掛載Ollama微調權重", "神經外掛轉譯", "PG-MOD-43-LORA"], False),
    "pg-sampler-engine": ("FACTORY_KNOWLEDGE", "邊緣異常案例自動捕獲與補課引擎", "推論遇到沒把握的低信心度怪題時自動抓下來存檔，留待夜間針對性補課強化時。", ["捕獲低信心異常案例", "邊界錯題收集補課", "pg-sampler-engine"], False),
    "pg-sandbox-forge": ("FACTORY_KNOWLEDGE", "本機 NVMe 鏡像沙盒隔離鍛造爐", "需要在 `C:\\Users\\user\\mirror_sandbox` 隔離高速編譯、壓測完再乾淨搬回母庫（嚴禁雲端硬碟直接編譯）時。", ["在鏡像沙盒隔離建置", "用沙盒工序做", "pg-sandbox-forge"], True),
    "pg_ultimate_blacktech": ("FACTORY_KNOWLEDGE", "三大前沿黑科技融合引擎 (TTC+RL+流形)", "攻堅頂級 AI 大獎賽，需要同時結合測試期深度思考（Test-Time Compute）與強化學習驗證時。", ["啟動三大黑科技融合", "深度思考攻堅賽題", "pg_ultimate_blacktech"], False),
    "phantom-evolution-suite": ("FACTORY_KNOWLEDGE", "全模組體檢與批次演化套件", "定期對模組庫做批次健康掃描，找出缺測試或缺文件的模組自動補齊升級時。", ["批次體檢升級模組庫", "執行演化套件掃描", "phantom_evolution_suite"], False),
    "phantom-new-module-engineer-v2": ("FACTORY_KNOWLEDGE", "三動工法新模組標準建置工程師 v2.0", "從零開始新建一顆標準 PHANToM 模組（建抽屜骨架 ➔ 寫雙軌代碼 ➔ 跑雙關壓測封箱）時。", ["用三動工法建新模組", "標準流程開新模組", "phantom-new-module-engineer-v2"], True),
    "physics-lora-healing": ("FACTORY_KNOWLEDGE", "物理誤差線上微調自癒引擎", "模擬環境與真實硬體有落差（Sim-to-Real Gap），用少量實測數據快速微調修正模型誤差時。", ["修正模擬與實機誤差", "物理誤差微調自癒", "physics_lora_healing"], False),
    "singularity-nocturnal-dream-daemon": ("FACTORY_KNOWLEDGE", "24/7 夜間閒置自主夢境自學守護進程", "鍵鼠閒置超過 5 分鐘且顯存空閒時，自動在背景用免費雲端複習當日經驗並寫入知識庫時。", ["檢查24/7夢境自學狀態", "啟動夜間閒置自學", "PG-MOD-51"], True),
    "singularity-pyo3-zerocopy-core": ("FACTORY_KNOWLEDGE", "Rust + PyO3 零拷貝混合編譯核心", "Python 程式某個迴圈太慢，需要把它改寫成 Rust 編譯成 Python 可直接零拷貝呼叫的極速模組時。", ["把Python瓶頸改寫PyO3", "Rust加速Python模組", "PG-MOD-52"], False),
    "skill-distiller-reverse-learning": ("FACTORY_KNOWLEDGE", "優秀作品逆向拆解與技能蒸餾器", "看到別人的得獎開源專案、強大網頁或工具，想逆向拆解它的核心架構變成我們自己的技能時。", ["逆向拆解這個開源專案", "把別人的強項蒸餾成技能", "PG-MOD-65"], True),
    "skill_auto_dock_six_domains": ("FACTORY_KNOWLEDGE", "新模組「即產即接」六大領域自動共接總綱", "任何新模組做完當下，自動完成六大類歸隊、寫入四大 SSOT 總帳、掛上路由與實跑驗收時。", ["新模組共接六大架構", "即產即接寫入四大總帳", "小米共接囉"], True),
    "sovereign-forge-nexus": ("FACTORY_KNOWLEDGE", "跨語言算子與套件統一鍛造中樞", "同專案混用 Rust、Python、WASM 與前端腳本，需要統一建置打包與版本對齊時。", ["跨語言統一打包建置", "Rust與WASM聯合鍛造", "sovereign_forge_nexus"], False),
    "video-cognitive-evolver": ("FACTORY_KNOWLEDGE", "YouTube／教學影片核心提煉轉神兵工廠", "看到一支很棒的技術影片或教學連結，丟給小米說「提煉這支影片做成新模組」直接吸收精華時。", ["提煉這支影片做成新模組", "吸收YouTube影片技術", "video-cognitive-evolver"], True),

    # === 05 CAD_DIGITAL_TWIN ===
    "autocad-doc-vault": ("CAD_DIGITAL_TWIN", "AutoCAD 圖檔與工程表單資料庫管家", "管理大量 DWG 圖檔版本、工程變更單（ECN）與標準圖框書面格式歸檔時。", ["整理AutoCAD圖檔版本", "DWG圖庫與表單歸檔", "PG-MOD-36-VAULT"], False),
    "cad-layout-production-engine": ("CAD_DIGITAL_TWIN", "AutoCAD 圖框配置與批次出圖引擎", "線束或機構畫完後，自動套用標準圖框、調整視埠比例並批次輸出乾淨 PDF 圖紙時。", ["AutoCAD自動套圖框出圖", "批次匯出DWG轉PDF", "cad_layout_production_engine"], False),
    "cad-modules": ("CAD_DIGITAL_TWIN", "汽車線束 CAD 核心總成套件", "啟動全套汽車線束製圖底座（圖層規範、主幹線、分支點與連接器配置）時。", ["啟動汽車線束CAD套件", "線束製圖核心", "MOD_CAD_HARNESS_ENGINE"], False),
    "ecad-mcad-hil-engine": ("CAD_DIGITAL_TWIN", "電路板 (ECAD) ✕ 機構外殼 (MCAD) 干涉協同引擎", "檢查 KiCad 畫好的電路板零件高度、螺絲孔與接頭開口，裝進 3D 外殼會不會卡住撞機構時。", ["檢查PCB裝進外殼有無干涉", "電路與機構孔位對齊", "ecad_mcad_hil_engine"], True),
    "industrial-agent-cad-hal-nexus": ("CAD_DIGITAL_TWIN", "工業 CAD 指令轉硬體加工橋接中樞", "把 CAD 幾何參數直接對接到加工路徑、治具規格或自動化產線參數時。", ["CAD參數轉治具加工", "工業CAD硬體橋接", "PG-MOD-59"], False),
    "kicad-hil-engine": ("CAD_DIGITAL_TWIN", "KiCad 電路設計與硬體測試連動引擎", "設計 PCB 原理圖／Layout 並同步產出測試點清單與硬體在環檢測腳本時。", ["KiCad電路連動測試點", "PCB設計與測試腳本", "kicad_hil_engine"], False),
    "mod-autocad-component-engine": ("CAD_DIGITAL_TWIN", "AutoCAD 連接器圖塊與自動 BOM 表引擎", "建立標準汽車接頭圖塊（含端子孔位屬性），並從圖面一鍵精準統計出四層工業 BOM 料表時。", ["從AutoCAD萃取BOM表", "建立接頭屬性圖塊", "MOD_AUTOCAD_COMPONENT_ENGINE"], False),
    "mod-autocad-drawing-inspector": ("CAD_DIGITAL_TWIN", "AutoCAD 圖面識讀與漏標防呆巡檢員", "拿到客戶舊圖或剛畫完圖，自動掃描有無斷線、重疊文字、漏標尺寸或圖層放錯時。", ["檢查AutoCAD圖面錯誤", "掃描DWG斷線與漏標", "MOD_AUTOCAD_DRAWING_INSPECTOR"], False),
    "mod-autocad-routing": ("CAD_DIGITAL_TWIN", "AutoCAD 線束正交拉線與分支導引引擎", "在 AutoCAD 梳理全車主幹線、垂直分支與 45° 斜角神經走線，確保線條整齊零斜亂交錯時。", ["AutoCAD線束自動拉線", "梳理主幹與分支走線", "MOD_AUTOCAD_ROUTING"], False),
    "mod-harness-engine": ("CAD_DIGITAL_TWIN", "車規線束長度計算、壓降與線徑選型引擎", "根據電流大小與走線長度，自動驗算電線壓降、匹配合適線徑（AWG/mm²）與保險絲規格時。", ["驗算線束線徑與壓降", "計算分支線長與端子選型", "MOD_HARNESS_ENGINE"], True),
    "mod-kicad-eda-nexus": ("CAD_DIGITAL_TWIN", "KiCad 自動化原理圖、PCB 與打樣包中樞", "用腳本輔助產生 KiCad 電路圖、檢查 DRC 電氣規則並一鍵打包 Gerber / 嘉立創打樣檔時。", ["生成KiCad電路與Gerber打樣包", "跑PCB電氣DRC檢查", "MOD_KICAD_EDA_NEXUS"], True),
    "mod-mold-engine": ("CAD_DIGITAL_TWIN", "塑膠射出模具拔模角、肉厚與縮水率檢查引擎", "外殼準備開塑膠模具量產前，檢查有無倒扣無法脫模、肉厚不均縮水或分模線問題時。", ["檢查外殼開模拔模角與肉厚", "射出模具可行性評估", "PG-MOD-29-MOLD"], True),
    "mod-pcb-enclosure-generator": ("CAD_DIGITAL_TWIN", "PCB 防水卡扣外殼 STEP/STL 雙軌自動生成器", "輸入電路板長寬高、螺絲孔與接頭位置，一鍵算出可直接 3D 列印（STL）與進 CAD 修改（STEP）的上下蓋外殼時。", ["依PCB尺寸自動生成外殼", "產出外殼STEP與STL檔", "PG-MOD-50-PCB"], True),
    "mod-poe-net-sentinel": ("EDGE_PHYSICS", "PoE 供電預算 ✕ 攝影機 VLAN 隔離 ✕ 網路線長度哨兵", "規劃網路攝影機／監視器 PoE 供電，檢查 120W 預算夠不夠、網路線超過 100m 會不會斷、攝影機網段有沒有誤連到主機網際網路，或怕 48V 燒壞一般網卡時。", ["PoE供電", "PoE預算", "網路攝影機", "監視器供電", "VLAN隔離", "網路線長度", "PG-MOD-93"], True),
    "mod-solidworks-export-engine": ("CAD_DIGITAL_TWIN", "SolidWorks 雙軌轉檔與輕量幾何匯出引擎", "把 SolidWorks 零件／組合件批次轉成 STEP、STL、OBJ 或輕量化展示模型供下游使用時。", ["SolidWorks批次轉STEP與STL", "匯出3D機構模型", "MOD_SOLIDWORKS_EXPORT_ENGINE"], True),
    "mod-solidworks-parametric-engine": ("CAD_DIGITAL_TWIN", "SolidWorks 參數化尺寸驅動建模引擎", "只要改幾個關鍵長寬孔距參數，就自動驅動更新整套 3D 支架、外殼與工程圖尺寸時。", ["參數化修改SolidWorks模型", "尺寸驅動更新3D機構", "MOD_SOLIDWORKS_PARAMETRIC_ENGINE"], False),
    "mod-vna-phy-impedance": ("CAD_DIGITAL_TWIN", "高速線束／PCB 特徵阻抗 (VNA) 與串音防禦引擎", "走高速 CAN-FD、車載乙太網或射頻訊號線時，驗算 100Ω/120Ω 差分阻抗匹配與抗串音干擾時。", ["驗算CAN-FD差分阻抗匹配", "高速走線阻抗與串音分析", "PG-MOD-84-VNA"], False),
    "pg-cad-component-engine": ("CAD_DIGITAL_TWIN", "第 36 神兵：AutoCAD 圖塊庫、LISP 批次與 BOM 引擎", "實戰處理 TGB 等車廠線束圖塊定義、端子孔號對齊、LISP 批次自動化與匯出 PDF/XLSX/CSV 全套 BOM 時。", ["執行第36神兵圖塊與BOM萃取", "LISP批次處理接頭屬性", "PG-MOD-36"], True),
    "pg-cad-drafting-routing": ("CAD_DIGITAL_TWIN", "第 35 神兵：AutoCAD 精密製圖與標準走線引擎", "嚴格依 Rule 98~102 與 01~07 七大標準圖層繪製工程級線束主幹與端點套準時。", ["執行第35神兵標準拉線", "七大標準圖層精密製圖", "PG-MOD-35"], True),
    "pg-cad-drawing-inspector": ("CAD_DIGITAL_TWIN", "第 37 神兵：AutoCAD 五階圖面解構與智審引擎", "出圖交付前執行「圖層➔圖塊➔走線閉環➔孔號對應➔文字防重疊」五階嚴格審圖時。", ["執行第37神兵五階圖面智審", "出圖前全自動審圖", "PG-MOD-37"], True),
    "pg-cad-ground-truth-harness": ("CAD_DIGITAL_TWIN", "第 38 神兵：線束真身數據萃取與尺寸圖層隔離引擎", "從複雜原圖精準抽取出每一段線束真實長度、隔離尺寸標註層並驗證雙向連通零懸空時。", ["萃取線束真身數據與線長", "雙層套準零懸空驗收", "PG-MOD-38-HARNESS"], True),
    "pg-cad-layout-production": ("CAD_DIGITAL_TWIN", "第 34 神兵：AutoCAD 標準圖紙排版與量產出圖引擎", "將完成的線束圖排版進 A1/A2/A3 標準工程圖框、對齊標題欄與料表直接交付工廠生產時。", ["執行第34神兵標準出圖排版", "工程圖框與標題欄排版", "PG-MOD-34"], False),
    "pg-mod-cad-sovereign-suite": ("CAD_DIGITAL_TWIN", "AutoCAD 主權工程旗艦總裝大套件", "一次掛載「排版(34)＋拉線(35)＋圖塊BOM(36)＋五階智審(37)＋真身萃取(38)」全套線束武器鏈時。", ["掛載AutoCAD全套線束旗艦", "啟動CAD五大神兵聯動", "PG_MOD_CAD_SOVEREIGN_SUITE"], True),
    "pg-mod-circuit-analyst": ("CAD_DIGITAL_TWIN", "電路原理分析、壓降功耗與故障排查師", "看電路圖分析分壓、MOSFET 開關、保護二極體、電源紋波或排查為什麼板子發燙／不動作時。", ["幫我分析這張電路圖", "計算電路功耗與排查故障", "PG-MOD-CIRCUIT-ANALYST"], True),
    "product_modular_edc": ("CAD_DIGITAL_TWIN", "模組化戶外戰術 EDC 硬體機構與 BOM 引擎", "設計快拆卡扣、戰術隨身工具（EDC）、防水密封槽、鋁合金／鈦合金 CNC 件與成本 BOM 表時。", ["設計模組化戰術EDC機構", "估算硬體零件BOM成本", "product_modular_edc"], True),

    # === 06 HUD_PITCH_PROVOST ===
    "auto_submit": ("HUD_PITCH_PROVOST", "全球黑客松零中文洩漏檢查與自動交件矩陣", "Devpost / Kaggle / DoraHacks 交件前，自動掃描英文文案確保 0% 中文字殘留並打包提交素材時。", ["檢查英文交件零中文殘留", "打包黑客松提交素材", "auto_submit"], True),
    "cinema-extension": ("HUD_PITCH_PROVOST", "好萊塢電影級光影與鏡頭特效擴充包", "為產品展示或比賽影片加上電影級景深、體積光、金屬反光與流暢轉場特效時。", ["加上好萊塢電影光影特效", "升級影片鏡頭質感", "cinema_extension"], False),
    "dynamic-diagram-engine": ("HUD_PITCH_PROVOST", "零依賴互動式動態圖表網頁生成器", "需要把枯燥數據或系統流程做成「滑鼠移過去會發光展開細節」的單一互動 HTML 圖表時。", ["做互動式動態流程圖網頁", "生成可點擊展開的架構圖", "PG-MOD-31-DYNAMIC-DIAGRAM"], True),
    "hackathon-demo-video-pipeline": ("HUD_PITCH_PROVOST", "1440P 好萊塢黑客松實機展示影片流水線", "需要錄製並合成「1440P 60FPS＋80% 安全字幕框＋清晰旁白對嘴鎖相」的高水準參賽 Demo 影片時。", ["製作1440P黑客松Demo影片", "啟動好萊塢賽事影片流水線", "hackathon-demo-video-pipeline"], True),
    "hackathon_director": ("HUD_PITCH_PROVOST", "AI 賽事影片導演（-14 LUFS 響度與安全框校驗）", "自動編排比賽影片分鏡節奏、校正廣播級人聲響度（-14 LUFS）並檢查字幕不壓邊時。", ["編排比賽影片分鏡與音量校驗", "檢查影片字幕安全框", "hackathon_director"], False),
    "maya-pbr-luxury-engine": ("HUD_PITCH_PROVOST", "Apple 精品發表會級金屬／玻璃 PBR 材質渲染引擎", "需要把硬體產品渲染出像 Apple 官網一樣細膩的陽極氧化鋁、拉絲鈦金屬或毛玻璃高級質感時。", ["渲染Apple精品級金屬材質", "高級工業設計棚拍質感", "maya-pbr-luxury-engine"], True),
    "mission_dashboard": ("HUD_PITCH_PROVOST", "指揮所戰情動態儀表板與 7 吋監視器", "設計或更新 `:9091/hud` 7 吋副螢幕戰情面板，一眼看清任務進度、顯存與過河狀態時。", ["更新7吋戰情儀表板", "開啟指揮所動態看板", "mission_dashboard"], True),
    "mod-72-rapid-strike": ("HUD_PITCH_PROVOST", "72 小時黑客松極速破題與奪冠架構引擎", "剛報完一場新黑客松、時間緊迫，需要快速鎖定評審評分痛點並排定 72 小時必勝衝刺藍圖時。", ["排定72小時黑客松衝刺計畫", "分析賽題評審得分點", "MOD_72_RAPID_STRIKE"], True),
    "mod-73-pitch-engine": ("HUD_PITCH_PROVOST", "黑客松奪冠簡報、故事線與評審問答引擎", "撰寫打動評審的 3 分鐘電梯簡報講稿、Devpost 專案故事（Problem ➔ Solution ➔ Impact）時。", ["撰寫黑客松奪冠簡報與講稿", "寫Devpost參賽文案", "MOD_73_PITCH_ENGINE"], True),
    "mod-75-provost-marshal": ("HUD_PITCH_PROVOST", "憲兵總長：排版美學與規格紀律糾察官", "簡報、文件或網頁完成後上場挑刺，抓出字太小、撞框、配色髒亂或違反憲法規範的問題時。", ["請憲兵總長檢查排版與規範", "挑出簡報網頁版面瑕疵", "MOD_75_PROVOST_MARSHAL"], False),
    "mod-agent-3d-67js": ("HUD_PITCH_PROVOST", "3D 商品展示台 ✕ AI 3D 導演引擎 (67js / OpenUSD)", "要把產品做成網頁 360° 旋轉互動商品台、自動出賣場棚拍旋轉短片、匯出 OpenUSD 手機 AR 預覽，或做黑客松前 30 秒 3D 互動展廳時。", ["商品展示台", "賣場3D", "商品旋轉影片", "67js"], True),
    "mod-agent-desktop-diorama-4d": ("HUD_PITCH_PROVOST", "桌面 4D 微縮模型劇場與粒子特效引擎", "把工作流程或代理協同過程做成「精緻立體微縮沙盤（Diorama）＋光影粒子動畫」視覺展示時。", ["製作4D微縮沙盤展示", "立體桌面劇場動畫", "PG-MOD-79"], False),
    "mod-ai-music-video-pipeline": ("HUD_PITCH_PROVOST", "AI 配樂歌曲生成與節奏卡點 MV 流水線", "需要為產品宣傳片、教學影片或創作專案生成專屬背景配樂並按鼓點自動剪輯畫面時。", ["製作AI配樂與節奏卡點MV", "生成宣傳片專屬配樂", "mod_ai_music_video_pipeline"], False),
    "mod-hackathon-daily-anchor-ss": ("HUD_PITCH_PROVOST", "賽題連生活：反理論化白話包裝錨定器", "賽題太硬核抽象怕評審聽不懂，強制把技術轉成「3 個日常生活高痛點場景＋前 30 秒零術語開場」時。", ["把硬核賽題連到生活痛點", "前30秒零術語白話開場", "PG-MOD-86"], True),
    "mod-omni-contest-creative-engine": ("HUD_PITCH_PROVOST", "全類型創意競賽點子發想與亮點放大器", "想破頭不知道這場比賽做什麼題目最吸睛，需要產生 3 組高差異化、評審眼睛一亮的創意提案時。", ["發想3組高勝率比賽創意", "放大作品差異化亮點", "MOD_OMNI_CONTEST_CREATIVE_ENGINE"], False),
    "mod-space-ai-infomotion-learner": ("HUD_PITCH_PROVOST", "高質感資訊動態圖表動畫 (Infomotion) 引擎", "把複雜的技術數據、市場規模或架構對比做成流暢高級的「動態資訊圖表動畫短片」時。", ["製作數據動態資訊圖表動畫", "Infomotion科技短片", "PG-MOD-82"], False),
    "mod-teleprompter-3d": ("HUD_PITCH_PROVOST", "3D 懸浮提詞機與高衝擊 Tech Demo 劇場", "錄製真人／語音解說 Demo 時提供滾動提詞，並同步在畫面上疊加科技感動態數據字卡時。", ["開啟3D錄影提詞機", "疊加Tech Demo動態字卡", "MOD_TELEPROMPTER_3D"], False),
    "mod-typesetting-scroll": ("HUD_PITCH_PROVOST", "天卷級長文白皮書與精密排版引擎", "需要把技術報告、操作手冊或標案企劃書排版成雜誌／教科書等級的乾淨 PDF／網頁時。", ["天卷級報告精美排版", "生成高質感技術手冊PDF", "mod_typesetting_scroll"], False),
    "mod-typography-bridge": ("HUD_PITCH_PROVOST", "字體階層、留白比例與防壓字排版橋接器", "統一控制簡報、影片字卡與 7 吋看板的字級大小、行距與 35% 呼吸留白，杜絕文字擠成一團時。", ["優化字體大小與留白比例", "修正畫面文字擁擠壓邊", "MOD_TYPOGRAPHY_BRIDGE"], False),
    "mod-video-render-engine": ("HUD_PITCH_PROVOST", "廣播級 60FPS 影片合成與骨架調色引擎", "將多段錄影、字卡、特效與音軌高速渲染合成為色彩精準的最終 MP4 成品檔時。", ["高速合成60FPS最終影片", "廣播級影片調色輸出", "MOD_VIDEO_RENDER_ENGINE"], False),
    "mod-motion-skills-orchestrator": ("HUD_PITCH_PROVOST", "確定性程式動畫與自動看片審查編排器", "要用程式寫精準時間軸、1.35x 阻尼彈簧、錯開進場動效，並自動抽幀檢查 Title-Safe 與文字不重疊再輸出時（3D 仍交給 PG-MOD-92，避免重複造輪）。", ["Code-as-Motion", "確定性動畫時間軸", "自動看片驗收", "PG-MOD-96"], True),
    "mod_74_macro_topology_compactor": ("HUD_PITCH_PROVOST", "四盒極簡架構圖壓縮器 (<=4 Nodes)", "架構圖畫得像蜘蛛網太複雜，強制幫您濃縮成「不超過 4 個核心方塊」讓高管與評審 5 秒看懂時。", ["把複雜架構圖濃縮成4盒", "極簡化系統架構圖", "MOD_74_MACRO_COMPACTOR"], True),
    "pg-cinema-craftsmanship-toolkit": ("HUD_PITCH_PROVOST", "影片抽幀聯絡簿檢查 ✕ 音畫零漂移修補工具箱", "影片輸出後自動抽幀拼成九宮格檢查有無黑畫面／破圖，並修正聲音與字幕不同步的問題時。", ["影片抽幀檢查破圖黑屏", "修正影片音畫不同步", "pg-cinema-craftsmanship-toolkit"], True),
    "pg-showcase-cinema": ("HUD_PITCH_PROVOST", "劇院級實機互動 Live Demo 展演引擎", "路演現場或錄影時，把真實後端數據連動到超炫前端大螢幕做即時互動展示（絕非假動畫）時。", ["打造實機連動Live Demo展台", "劇院級互動展示頁", "MOD-102-SHOWCASE-CINEMA"], False),
    "phantom-m320-chloe-context-dub": ("HUD_PITCH_PROVOST", "多語境專業配音與雙語精準字幕引擎", "需要把中文解說轉成自然道地的英文（或多國語言）專業配音與時間軸精準對齊的雙語字幕時。", ["生成專業英文配音與雙語字幕", "影片多語配音上字幕", "PG-MOD-48-DUB"], True),
    "phantom-tui-engine": ("HUD_PITCH_PROVOST", "華爾街機構級深色終端機介面 (TUI) 模板引擎", "需要打造超帥、零破框對齊的深色專業終端機控制台或瑞士極簡風數據儀表板時。", ["套用機構級深色終端介面", "美化CLI控制台版面", "phantom-tui-engine"], False),
    "ppt-layout-sanitizer": ("HUD_PITCH_PROVOST", "PPT 簡報自動防爆框、去重疊與版面淨化器", "做完 `.pptx` 簡報後，自動掃描每一頁文字有無超出邊界、圖文重疊並一鍵修齊版面時。", ["檢查修齊PPT爆框與重疊", "跑PPT版面自動淨化", "PG-MOD-53"], True),
    "s-tier-report-engine": ("HUD_PITCH_PROVOST", "S 級高管決策報告與投資提案生成器", "撰寫給老闆、客戶或評審看的結構化決策簡報／商業白皮書（結論先行＋關鍵指標圖表）時。", ["產出S級高管決策報告", "撰寫商業提案白皮書", "s_tier_report_engine"], True),
    "sovereign-devsec-cinema-ss": ("HUD_PITCH_PROVOST", "資安攻防視覺化劇院引擎 (DevSec Cinema)", "參加資安或防禦類比賽，需要把枯燥的封包攔截、漏洞修補與攻擊阻斷過程拍成超有張力的視覺化動態展示時。", ["資安攻防視覺化展示", "封包攔截動態劇場", "PG-MOD-42-CINEMA"], False),
    "teleprompter-streamer": ("HUD_PITCH_PROVOST", "1440P 串流直播提詞與即時數據疊圖神兵", "邊講解邊錄影／直播展示時，提供視線不飄移的螢幕提詞與即時系統指標浮動視窗時。", ["啟動1440P直播提詞疊圖", "錄影視線對齊提詞", "PG-MOD-09-VIS"], False),
    "web-3d-cinema-director": ("HUD_PITCH_PROVOST", "純網頁 3D 全息電影運鏡導演模組", "免安裝軟體，直接在瀏覽器裡編排 3D 全息科技場景、粒子流與自動攝影機運鏡動畫時。", ["建立純網頁3D全息運鏡場景", "瀏覽器3D電影動畫", "PG-MOD-19-CINEMA"], False),
    "web-3d-cinema-packaging": ("HUD_PITCH_PROVOST", "好萊塢 3D 虛擬攝影棚光學包裝模組", "為既有 3D 模型或展示網頁套上專業攝影棚燈光陣列、地面反射、暗角與電影膠片色調時。", ["套用好萊塢3D虛擬攝影棚燈光", "升級網頁3D光學包裝", "PG-MOD-20-CINEMA2"], False),
}



# === 2026-12-11 DOJO 對接補錄（29 模組全覆蓋・append-only・鍵後插入）===
CURATED.update({
    'abudhabi-health-edge-guard': ('EDGE_PHYSICS', 'PHANToM Grid PG-MOD-28', 'PHANToM Grid PG-MOD-28 (abudhabi_health_edge_guard) — PHANTOM GRID :: PG-MOD-28 Sovereign Bio-Edge & Federated Health Guard (Abu Dhabi $105K Challenge', ['abudhabi_health_edge_guard', 'abudhabi-health-edge-guard', 'ABUDHABI_HEALTH_EDGE_GUARD'], False),
    'aftermath-demo-video-engine': ('HUD_PITCH_PROVOST', 'PHANToM Grid PG-MOD-VIDEO-AFTERMATH-STUDIO', 'PHANToM Grid PG-MOD-VIDEO-AFTERMATH-STUDIO (aftermath_demo_video_engine) — PG-MOD-VIDEO-AFTERMATH-STUDIO (aftermath_demo_video_engine). Armed with <=1', ['aftermath_demo_video_engine', 'aftermath-demo-video-engine', 'AFTERMATH_DEMO_VIDEO_ENGINE'], False),
    'auto_submit': ('HUD_PITCH_PROVOST', '全球黑客松零中文洩漏檢查與自動交件矩陣', 'Devpost / Kaggle / DoraHacks 交件前，自動掃描英文文案確保 0% 中文字殘留並打包提交素材時。', ['檢查英文交件零中文殘留', '打包黑客松提交素材', 'auto_submit', 'global_hackathon_auto_submission_matrix', 'global-hackathon-auto-submission-matrix', 'GLOBAL_HACKATHON_AUTO_SUBMISSION_MATRIX'], True),
    'autonomous-agent-swarm-war-room': ('ORCHESTRATOR', 'PHANToM Grid PG-MOD-AUTONOMOUS-AGENT-SWARM-WAR-ROOM', 'PHANToM Grid PG-MOD-AUTONOMOUS-AGENT-SWARM-WAR-ROOM (autonomous_agent_swarm_war_room) — 🏛️ PHANToM GRID :: `AUTONOMOUS_AGENT_SWARM_WAR_ROOM` (多智能體自主對抗', ['autonomous_agent_swarm_war_room', 'autonomous-agent-swarm-war-room', 'AUTONOMOUS_AGENT_SWARM_WAR_ROOM', 'swarm_war_room', 'swarm-war-room', 'SWARM_WAR_ROOM'], False),
    'colosseum-codex-nexus': ('ORCHESTRATOR', 'PHANToM Grid PG-MOD-56-COLOSSEUM-CODEX', 'PHANToM Grid PG-MOD-56-COLOSSEUM-CODEX (colosseum_codex_nexus) — PHANToM GRID :: PG-MOD-56-COLOSSEUM-CODEX (colosseum_codex_nexus). Armed with <=1.85u', ['colosseum_codex_nexus', 'colosseum-codex-nexus', 'COLOSSEUM_CODEX_NEXUS'], False),
    'm-cinematic-blossom-pruning-wisdom': ('HUD_PITCH_PROVOST', 'm_cinematic_blossom_pruning_wisdom', 'm_cinematic_blossom_pruning_wisdom — 需要 7 吋看板、簡報、提詞、演示影片或資料可視化時。觸發語：M_Cinematic_Blossom_Pruning_Wisdom、Cinematic Blossom Pruning、cinematic、影片渲染。', ['M_Cinematic_Blossom_Pruning_Wisdom', 'M-Cinematic-Blossom-Pruning-Wisdom', 'M_CINEMATIC_BLOSSOM_PRUNING_WISDOM', 'mod_blossom_pruning_wisdom', 'mod-blossom-pruning-wisdom', 'MOD_BLOSSOM_PRUNING_WISDOM'], False),
    'm-cinematic-custom-scene': ('HUD_PITCH_PROVOST', 'm_cinematic_custom_scene', 'm_cinematic_custom_scene — 需要 7 吋看板、簡報、提詞、演示影片或資料可視化時。觸發語：M_Cinematic_Custom_Scene、Cinematic Custom Scene、cinematic、影片渲染。', ['M_Cinematic_Custom_Scene', 'M-Cinematic-Custom-Scene', 'M_CINEMATIC_CUSTOM_SCENE'], False),
    'mission_dashboard': ('HUD_PITCH_PROVOST', '指揮所戰情動態儀表板與 7 吋監視器', '設計或更新 `:9091/hud` 7 吋副螢幕戰情面板，一眼看清任務進度、顯存與過河狀態時。', ['更新7吋戰情儀表板', '開啟指揮所動態看板', 'mission_dashboard', 'unified_mission_command_dashboard', 'unified-mission-command-dashboard', 'UNIFIED_MISSION_COMMAND_DASHBOARD'], True),
    'mod-agentic-kyc-forensics': ('ZDR_GOVERNANCE', 'Mod Agentic Kyc Forensics', 'Mod Agentic Kyc Forensics — 需要跨模組調度、任務拆解、狀態匯流排或全軍總控時。觸發語：MOD_AGENTIC_KYC_FORENSICS、Agentic Kyc Forensics、Agentic、多智能體。', ['MOD_AGENTIC_KYC_FORENSICS', 'MOD-AGENTIC-KYC-FORENSICS'], False),
    'mod-agentic-swarm-sre': ('ORCHESTRATOR', 'PHANToM Grid MOD_AGENTIC_SWARM_SRE', 'PHANToM Grid MOD_AGENTIC_SWARM_SRE (AWS / Qloo 代理式多智能體協同、SRE 混沌壓測與決策閘道)', ['mod_agentic_swarm_sre', 'mod-agentic-swarm-sre', 'MOD_AGENTIC_SWARM_SRE'], False),
    'mod-alexa-mcp-server': ('ORCHESTRATOR', 'Mod Alexa Mcp Server', 'Mod Alexa Mcp Server — 需要跨模組調度、任務拆解、狀態匯流排或全軍總控時。觸發語：MOD_ALEXA_MCP_SERVER、Alexa Mcp Server、Alexa。', ['mod_alexa_mcp_server', 'mod-alexa-mcp-server', 'MOD_ALEXA_MCP_SERVER'], False),
    'mod-analog-feedback-stabilizer': ('EDGE_PHYSICS', '兩極點類比回授穩定器 V2-SS', '兩極點類比回授穩定器 V2-SS（MOD_ANALOG_FEEDBACK_STABILIZER_V2_SS）。當使用者說「類比回授」「回授穩定」「相位裕度」「米勒電容」「靜態工作點」「感測器前級」「analog feedback」「phase margin」時使用。統一 CLI：analog_sta', ['MOD_ANALOG_FEEDBACK_STABILIZER_V2_SS', 'MOD-ANALOG-FEEDBACK-STABILIZER-V2-SS'], False),
    'mod-chi-bench-healthcare-agent': ('EDGE_PHYSICS', 'PHANToM Grid MOD_CHI_BENCH_HEALTHCARE_AGENT', 'PHANToM Grid MOD_CHI_BENCH_HEALTHCARE_AGENT (mod_chi_bench_healthcare_agent) — PHANToM Grid :: MOD_CHI_BENCH_HEALTHCARE_AGENT (mod_chi_bench_healthcar', ['mod_chi_bench_healthcare_agent', 'mod-chi-bench-healthcare-agent', 'MOD_CHI_BENCH_HEALTHCARE_AGENT'], False),
    'mod-gemma4-coding-agent': ('FACTORY_KNOWLEDGE', 'PHANToM Grid MOD_GEMMA4_CODING_AGENT', 'PHANToM Grid MOD_GEMMA4_CODING_AGENT (mod_gemma4_coding_agent) — PHANToM Grid :: MOD_GEMMA4_CODING_AGENT (mod_gemma4_coding_agent) Sovereign Module. A', ['mod_gemma4_coding_agent', 'mod-gemma4-coding-agent', 'MOD_GEMMA4_CODING_AGENT'], False),
    'mod-harbor-rdma-bridge': ('ORCHESTRATOR', 'PHANToM Grid PG-MOD-104-HARBOR-RDMA-BRIDGE', 'PHANToM Grid PG-MOD-104-HARBOR-RDMA-BRIDGE (mod_harbor_rdma_bridge) — Apple Harbor MLX x Thunderbolt 5 RDMA Heterogeneous Compute Bridge. 短呼叫語：接TB5、拉機', ['mod_harbor_rdma_bridge', 'mod-harbor-rdma-bridge', 'MOD_HARBOR_RDMA_BRIDGE'], False),
    'mod-remotion-headless-render': ('HUD_PITCH_PROVOST', '確定性無頭渲染 V3-SS', '確定性無頭渲染 V3-SS（MOD_REMOTION_HEADLESS_RENDER）。當使用者說「無頭渲染」「參數化影片」「JSON轉影片」「逐格截圖」「ffprobe驗幀」「安全區像素檢查」「headless render」「remotion render」時使用。模型只准寫 JSON，Chro', ['MOD_REMOTION_HEADLESS_RENDER', 'MOD-REMOTION-HEADLESS-RENDER'], False),
    'mod-solana-dvp-fsm': ('ZDR_GOVERNANCE', 'Mod Solana Dvp Fsm', 'Mod Solana Dvp Fsm — 需要跨模組調度、任務拆解、狀態匯流排或全軍總控時。觸發語：MOD_SOLANA_DVP_FSM、Solana Dvp Fsm、Solana。', ['mod_solana_dvp_fsm', 'mod-solana-dvp-fsm', 'MOD_SOLANA_DVP_FSM'], False),
    'mod-sovereign-apex-learner': ('FACTORY_KNOWLEDGE', 'PHANToM Grid PG-MOD-103-SOVEREIGN-APEX-LEARNER', 'PHANToM Grid PG-MOD-103-SOVEREIGN-APEX-LEARNER (mod_sovereign_apex_learner) — Sovereign Apex Self-Evolving Learning and Zero-Residue Governance Core (', ['mod_sovereign_apex_learner', 'mod-sovereign-apex-learner', 'MOD_SOVEREIGN_APEX_LEARNER'], False),
    'mod-titanpay-core': ('ZDR_GOVERNANCE', 'Mod Titanpay Core', 'Mod Titanpay Core — 需要跨模組調度、任務拆解、狀態匯流排或全軍總控時。觸發語：MOD_TITANPAY_CORE、Titanpay。', ['mod_titanpay_core', 'mod-titanpay-core', 'MOD_TITANPAY_CORE'], False),
    'mod-unified-cad-omni-engine': ('CAD_DIGITAL_TWIN', '三軌 CAD 總裝引擎', '三軌 CAD 總裝引擎（MOD_UNIFIED_CAD_OMNI_ENGINE）。當使用者說「整合CAD」「三軌CAD」「DXF加GLB」「零件轉檔三軌」「CAD實話狀態」，或要把一份任務合約同時走 DXF / SolidWorks / glTF 三條路線並取得誠實可用性回報時使用。統一 CLI：o', ['MOD_UNIFIED_CAD_OMNI_ENGINE', 'MOD-UNIFIED-CAD-OMNI-ENGINE'], False),
    'mod-zdr-hard-isolation-2.0': ('ZDR_GOVERNANCE', 'PHANToM Grid MOD_ZDR_HARD_ISOLATION_2', 'PHANToM Grid MOD_ZDR_HARD_ISOLATION_2 (mod_zdr_hard_isolation_2.0) — 🏛️ PHANToM GRID :: `MOD_ZDR_HARD_ISOLATION_2.0` (硬體級安全沙盒與零殘留物理銷毀閘道 2.0). Armed wi', ['mod_zdr_hard_isolation_2.0', 'mod-zdr-hard-isolation-2.0', 'MOD_ZDR_HARD_ISOLATION_2.0'], False),
    'pg-force-tactile': ('EDGE_PHYSICS', 'PHANToM Grid 第 15 神兵 PG-MOD-15-TACT 力控觸覺物理沙盒', 'PHANToM Grid 第 15 神兵 PG-MOD-15-TACT 力控觸覺物理沙盒 (FM-VLA)。當任務涉及機器人力控反饋、觸覺滑移預測、6-DOF 扭矩向量即時閉環、接觸動力學或 forcetactile 命令時調用。配備 50GB 熔斷與 ZDR 0.00MB 置零。', ['force_tactile_sandbox', 'force-tactile-sandbox', 'FORCE_TACTILE_SANDBOX'], False),
    'pg-module-sovereign-fabricator': ('FACTORY_KNOWLEDGE', 'PHANToM Grid Sovereign Module module_sovereign_fabricator wi', 'PHANToM Grid Sovereign Module module_sovereign_fabricator with <=1.85us SRAM kernel, 50GB VRAM E-STOP, 1.35x damping, and 2-Pass ZDR (0.00MB).', ['module_sovereign_fabricator', 'module-sovereign-fabricator', 'MODULE_SOVEREIGN_FABRICATOR', 'sovereign_fabricator', 'sovereign-fabricator', 'SOVEREIGN_FABRICATOR'], False),
    'pg_ultimate_blacktech': ('FACTORY_KNOWLEDGE', '三大前沿黑科技融合引擎 (TTC+RL+流形)', '攻堅頂級 AI 大獎賽，需要同時結合測試期深度思考（Test-Time Compute）與強化學習驗證時。', ['啟動三大黑科技融合', '深度思考攻堅賽題', 'pg_ultimate_blacktech', 'mod_embodied_world_model_anchor', 'mod-embodied-world-model-anchor', 'MOD_EMBODIED_WORLD_MODEL_ANCHOR', 'mod_test_time_compute_router', 'mod-test-time-compute-router', 'MOD_TEST_TIME_COMPUTE_ROUTER'], False),
    'verifisuit-demo-video-engine': ('HUD_PITCH_PROVOST', 'Verifisuit Demo Video Engine', 'Verifisuit Demo Video Engine — 需要 7 吋看板、簡報、提詞、演示影片或資料可視化時。觸發語：VERIFISUIT_DEMO_VIDEO_ENGINE、Verifisuit Demo Video、Verifisuit、影片渲染。', ['verifisuit_demo_video_engine', 'verifisuit-demo-video-engine', 'VERIFISUIT_DEMO_VIDEO_ENGINE'], False),
    "mod-cross-platform-sync-guardian": ("CROSS_PLATFORM_SYNC", "跨平台同步守護 PG-MOD-105", "OpenCode 與 Antigravity 雙平台做事要互通時：開工先跑 wakeup 讀對方回執、驗封印，佔鎖 checkout、收工 checkin 聯集併 handoff。", ["跨平台同步", "雙平台互通", "Antigravity 同步", "OpenCode 同步", "PG-MOD-105"], True),
    "mod-lowvram-anime-pipeline": ("HUD_PITCH_PROVOST", "低配AI動畫短片三步管線 PG-MOD-106", "零成本離線低配 AI 動畫短片：ComfyUI 分鏡鎖定、Wan2.1-Lite/FramePack 圖生動畫、Kokoro TTS＋MoneyPrinterTurbo 自動配音字幕。", ["低配AI動畫短片", "ComfyUI Wan2.1", "零成本動畫管線", "PG-MOD-106"], False),
    "mod-muse-cloud-hand": ("ORCHESTRATOR", "Meta Muse 雲端離線外手 PG-MOD-107", "Tier 2 雲端外手：24H 靜默巡檢、跨站比價、信箱初篩草稿、Spaces 看板；隱私退出＋一律詢問＋強制停止詞，本地 Rust 覆核金額/日期/連結後才放行。", ["Muse雲端外手", "雲端外手巡檢", "Muse比價草稿", "球球入隊", "PG-MOD-107"], False),
})

def extract_mod_id(txt: str, slug: str) -> str:
    m = re.search(r"\b(PG-MOD-[A-Z0-9_-]+|MOD_[A-Z0-9_-]+|M11[0-9]_[A-Z0-9_-]+)\b", txt)
    if m:
        return m.group(1)
    return slug.upper()


def load_all_skills() -> List[Dict[str, Any]]:
    records: List[Dict[str, Any]] = []
    missing_curated: List[str] = []

    for d in sorted(SKILLS_DIR.iterdir()):
        if not d.is_dir():
            continue
        slug = d.name
        sm = d / "SKILL.md"
        txt = sm.read_text(encoding="utf-8", errors="replace") if sm.exists() else ""
        mod_id = extract_mod_id(txt, slug)

        if slug in CURATED:
            dom_id, zh_title, when_to_use, triggers, starred = CURATED[slug]
        else:
            missing_curated.append(slug)
            m_desc = re.search(r"^description:\s*(.+)$", txt, re.M)
            raw_desc = m_desc.group(1).strip().strip('"').strip("'") if m_desc else slug
            dom_id = "FACTORY_KNOWLEDGE"
            low = (slug + " " + raw_desc).lower()
            if any(k in low for k in ("cad", "kicad", "pcb", "solidworks", "harness", "mold", "edc")):
                dom_id = "CAD_DIGITAL_TWIN"
            elif any(k in low for k in ("video", "cinema", "pitch", "ppt", "hud", "3d", "teleprompter", "diagram", "report", "typography")):
                dom_id = "HUD_PITCH_PROVOST"
            elif any(k in low for k in ("zdr", "guard", "audit", "vault", "cloak", "crypto", "hallucination", "factpulse", "gate")):
                dom_id = "ZDR_GOVERNANCE"
            elif any(k in low for k in ("hil", "can", "motor", "foc", "bms", "thermal", "vibra", "stm32", "arduino", "physics", "humanoid", "robotics", "ncnn", "vehicle")):
                dom_id = "EDGE_PHYSICS"
            elif any(k in low for k in ("router", "swarm", "sync", "hub", "arbiter", "dojo", "omni", "jimi")):
                dom_id = "ORCHESTRATOR"
            zh_title = slug.replace("-", " ").replace("_", " ").title()
            when_to_use = raw_desc[:120]
            triggers = [slug, mod_id]
            starred = False

        records.append({
            "slug": slug,
            "mod_id": mod_id,
            "domain": dom_id,
            "title": zh_title,
            "when": when_to_use,
            "triggers": triggers,
            "starred": starred,
        })

    if missing_curated:
        print(f"[WARN] Uncurated skills ({len(missing_curated)}): {missing_curated}")
    else:
        print(f"[OK] 100% of {len(records)} skills matched curated Seven-Domain dictionary!")
    return records


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>PHANToM DOJO :: 七大類全軍技能百科與使用時機檢索台</title>
<style>
  :root {
    --bg: #070b14;
    --bg-card: #0f172a;
    --bg-card-hover: #131f38;
    --bg-elev: #1e293b;
    --border: #1e293b;
    --border-hover: #38bdf8;
    --text: #f1f5f9;
    --text-sub: #cbd5e1;
    --muted: #94a3b8;
    --accent: #38bdf8;
    --gold: #fbbf24;
    --green: #10b981;
    --chip-bg: rgba(56, 189, 248, 0.10);
    --chip-border: rgba(56, 189, 248, 0.32);
    --chip-text: #7dd3fc;
    --shadow: 0 10px 28px rgba(0, 0, 0, 0.35);
  }
  body.light {
    --bg: #f8fafc;
    --bg-card: #ffffff;
    --bg-card-hover: #f8fafc;
    --bg-elev: #f1f5f9;
    --border: #e2e8f0;
    --border-hover: #2563eb;
    --text: #0f172a;
    --text-sub: #334155;
    --muted: #64748b;
    --accent: #2563eb;
    --gold: #d97706;
    --green: #059669;
    --chip-bg: #eff6ff;
    --chip-border: #bfdbfe;
    --chip-text: #1d4ed8;
    --shadow: 0 6px 20px rgba(15, 23, 42, 0.06);
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    background: var(--bg);
    color: var(--text);
    font-family: "Microsoft JhengHei", "PingFang TC", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    line-height: 1.6;
    padding-bottom: 60px;
    transition: background 0.2s, color 0.2s;
  }

  /* Sticky Top Header */
  .top-header {
    position: sticky;
    top: 0;
    z-index: 40;
    backdrop-filter: blur(14px);
    background: color-mix(in srgb, var(--bg) 88%, transparent);
    border-bottom: 1px solid var(--border);
    padding: 14px 28px;
  }
  .header-inner {
    max-width: 1440px;
    margin: 0 auto;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 14px;
  }
  .brand-wrap { display: flex; align-items: center; gap: 12px; }
  .badge-dojo {
    background: rgba(56, 189, 248, 0.14);
    border: 1px solid var(--accent);
    color: var(--accent);
    font-weight: 800;
    font-size: 12px;
    padding: 4px 10px;
    border-radius: 6px;
    letter-spacing: 0.8px;
  }
  .brand-title h1 { font-size: 20px; font-weight: 800; letter-spacing: 0.5px; }
  .brand-title p { font-size: 12.5px; color: var(--muted); }
  .header-actions { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
  .hdr-btn {
    border: 1px solid var(--border);
    background: var(--bg-card);
    color: var(--text);
    padding: 7px 13px;
    border-radius: 8px;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
    text-decoration: none;
    display: inline-flex;
    align-items: center;
    gap: 6px;
    transition: all 0.15s;
  }
  .hdr-btn:hover { border-color: var(--accent); color: var(--accent); }

  .container { max-width: 1440px; margin: 0 auto; padding: 22px 28px 0; }

  /* Search & Quick Filter Bar */
  .search-panel {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 18px 20px;
    box-shadow: var(--shadow);
    margin-bottom: 20px;
  }
  .search-row {
    display: flex;
    gap: 12px;
    flex-wrap: wrap;
    align-items: center;
  }
  .search-box-wrap {
    flex: 1;
    min-width: 260px;
    position: relative;
  }
  .search-icon {
    position: absolute;
    left: 14px;
    top: 50%;
    transform: translateY(-50%);
    font-size: 16px;
    opacity: 0.7;
  }
  #searchInput {
    width: 100%;
    padding: 12px 40px 12px 42px;
    font-size: 15.5px;
    border-radius: 10px;
    border: 1.5px solid var(--border);
    background: var(--bg);
    color: var(--text);
    outline: none;
    font-family: inherit;
    transition: border-color 0.15s;
  }
  #searchInput:focus { border-color: var(--accent); }
  .clear-btn {
    position: absolute;
    right: 10px;
    top: 50%;
    transform: translateY(-50%);
    border: none;
    background: transparent;
    color: var(--muted);
    font-size: 16px;
    cursor: pointer;
    padding: 4px 6px;
    display: none;
  }
  .filter-pill {
    border: 1.5px solid var(--border);
    background: var(--bg);
    color: var(--text);
    padding: 10px 15px;
    border-radius: 10px;
    font-size: 13.5px;
    font-weight: 700;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    gap: 6px;
    transition: all 0.15s;
  }
  .filter-pill.active-star {
    border-color: var(--gold);
    background: rgba(251, 191, 36, 0.14);
    color: var(--gold);
  }
  .quick-scenarios {
    margin-top: 12px;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
    font-size: 12.5px;
    color: var(--muted);
  }
  .scen-tag {
    border: 1px solid var(--border);
    background: var(--bg-elev);
    color: var(--text-sub);
    padding: 3px 10px;
    border-radius: 999px;
    cursor: pointer;
    font-size: 12.5px;
    transition: all 0.15s;
  }
  .scen-tag:hover { border-color: var(--accent); color: var(--accent); }

  /* Seven Domains Grid */
  .domains-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(215px, 1fr));
    gap: 12px;
    margin-bottom: 22px;
  }
  .domain-card {
    background: var(--bg-card);
    border: 1.5px solid var(--border);
    border-radius: 12px;
    padding: 14px 15px;
    cursor: pointer;
    transition: all 0.16s;
    position: relative;
    overflow: hidden;
  }
  .domain-card:hover { transform: translateY(-2px); border-color: var(--dom-color, var(--accent)); }
  .domain-card.active {
    border-color: var(--dom-color, var(--accent));
    box-shadow: 0 0 0 1px var(--dom-color, var(--accent)), var(--shadow);
    background: color-mix(in srgb, var(--dom-color, var(--accent)) 9%, var(--bg-card));
  }
  .dom-top { display: flex; align-items: center; justify-content: space-between; margin-bottom: 6px; }
  .dom-icon-num { font-size: 18px; font-weight: 800; display: flex; align-items: center; gap: 7px; }
  .dom-count {
    font-size: 12px;
    font-weight: 800;
    padding: 2px 9px;
    border-radius: 999px;
    background: var(--bg-elev);
    color: var(--dom-color, var(--accent));
  }
  .dom-title { font-size: 14.5px; font-weight: 800; margin-bottom: 4px; }
  .dom-desc { font-size: 12px; color: var(--muted); line-height: 1.45; }

  /* Result Stats Bar */
  .stats-bar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 14px;
    font-size: 13.5px;
    color: var(--muted);
    flex-wrap: wrap;
    gap: 8px;
  }
  .stats-bar b { color: var(--text); }

  /* Skills Cards Grid */
  .skills-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(360px, 1fr));
    gap: 14px;
  }
  .skill-card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 13px;
    padding: 16px 18px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 12px;
    transition: border-color 0.15s, transform 0.15s;
    position: relative;
  }
  .skill-card:hover {
    border-color: var(--dom-color, var(--border-hover));
    background: var(--bg-card-hover);
  }
  .card-head { display: flex; align-items: flex-start; justify-content: space-between; gap: 8px; }
  .dom-pill {
    font-size: 11.5px;
    font-weight: 700;
    padding: 2px 8px;
    border-radius: 6px;
    background: color-mix(in srgb, var(--dom-color) 15%, transparent);
    color: var(--dom-color);
    border: 1px solid color-mix(in srgb, var(--dom-color) 35%, transparent);
    display: inline-flex;
    align-items: center;
    gap: 4px;
  }
  .star-badge {
    font-size: 11.5px;
    font-weight: 800;
    color: var(--gold);
    background: rgba(251, 191, 36, 0.12);
    border: 1px solid rgba(251, 191, 36, 0.35);
    padding: 2px 8px;
    border-radius: 6px;
  }
  .skill-title {
    font-size: 16.5px;
    font-weight: 800;
    margin-top: 7px;
    line-height: 1.35;
  }
  .skill-slug {
    font-family: Consolas, "Cascadia Code", monospace;
    font-size: 12px;
    color: var(--muted);
    margin-top: 2px;
  }
  .when-box {
    background: var(--bg-elev);
    border-left: 3px solid var(--dom-color, var(--accent));
    padding: 10px 12px;
    border-radius: 0 8px 8px 0;
    font-size: 13.8px;
    color: var(--text-sub);
  }
  .when-lbl {
    font-size: 11.5px;
    font-weight: 800;
    color: var(--dom-color, var(--accent));
    margin-bottom: 3px;
    display: block;
  }

  /* Trigger Copy Chips */
  .triggers-area { display: flex; flex-direction: column; gap: 7px; }
  .triggers-lbl {
    font-size: 11.5px;
    color: var(--muted);
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  .chips-wrap { display: flex; flex-wrap: wrap; gap: 6px; }
  .trig-chip {
    border: 1px solid var(--chip-border);
    background: var(--chip-bg);
    color: var(--chip-text);
    padding: 5px 10px;
    border-radius: 7px;
    font-size: 12.5px;
    font-weight: 700;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    gap: 5px;
    font-family: inherit;
    transition: all 0.14s;
  }
  .trig-chip:hover {
    transform: translateY(-1px);
    background: var(--accent);
    color: #fff;
    border-color: var(--accent);
  }
  .trig-chip.copied {
    background: var(--green) !important;
    border-color: var(--green) !important;
    color: #fff !important;
  }
  .copy-cmd-btn {
    border: 1px solid var(--border);
    background: transparent;
    color: var(--muted);
    font-size: 11.5px;
    font-weight: 700;
    padding: 3px 8px;
    border-radius: 6px;
    cursor: pointer;
    transition: all 0.14s;
  }
  .copy-cmd-btn:hover { border-color: var(--accent); color: var(--accent); }

  /* Toast Notification */
  .toast {
    position: fixed;
    bottom: 24px;
    right: 24px;
    z-index: 100;
    background: #059669;
    color: #ffffff;
    padding: 12px 18px;
    border-radius: 10px;
    font-size: 14px;
    font-weight: 700;
    box-shadow: 0 12px 30px rgba(0,0,0,0.35);
    transform: translateY(90px);
    opacity: 0;
    transition: all 0.22s ease;
    pointer-events: none;
    max-width: 90vw;
  }
  .toast.show { transform: translateY(0); opacity: 1; }

  .empty-box {
    grid-column: 1 / -1;
    text-align: center;
    padding: 48px 20px;
    background: var(--bg-card);
    border: 1px dashed var(--border);
    border-radius: 14px;
    color: var(--muted);
  }
</style>
</head>
<body>

<header class="top-header">
  <div class="header-inner">
    <div class="brand-wrap">
      <span class="badge-dojo">DOJO 2.0 · SKILLS ATLAS</span>
      <div class="brand-title">
        <h1>📚 PHANToM GRID 七大類全軍技能百科（__TOTAL_COUNT__ 顆現役神兵）</h1>
        <p>統帥免記編號速查表 · 依七大戰略板塊分類 · 點擊任一「觸發言」直接複製貼給小米或 Dojo</p>
      </div>
    </div>
    <div class="header-actions">
      <button class="hdr-btn" onclick="toggleTheme()" id="themeBtn">☀️ 切換淺色閱讀版</button>
      <a class="hdr-btn" href="http://127.0.0.1:9099" target="_blank">🧭 回 DOJO 統一終端 (:9099)</a>
      <a class="hdr-btn" href="./dojo_web_studio.html">🌐 3D 賽博大盤</a>
    </div>
  </div>
</header>

<main class="container">
  <section class="search-panel">
    <div class="search-row">
      <div class="search-box-wrap">
        <span class="search-icon">🔍</span>
        <input id="searchInput" type="text" placeholder="輸入你想做的事（例如：商品展示台、線束、PCB外殼、過河、防幻覺、馬達、黑客松影片…）" autocomplete="off" />
        <button class="clear-btn" id="clearBtn" onclick="clearSearch()" title="清除搜尋">✕</button>
      </div>
      <button class="filter-pill" id="starFilterBtn" onclick="toggleStarFilter()">⭐ 只看統帥常用主力 (__STAR_COUNT__)</button>
      <button class="filter-pill" onclick="resetAllFilters()">🔄 顯示全部 (__TOTAL_COUNT__)</button>
    </div>
    <div class="quick-scenarios">
      <span>💡 熱門情境一鍵查：</span>
      <span class="scen-tag" onclick="quickSearch('商品')">🛍️ 商品展示台 / 3D展廳</span>
      <span class="scen-tag" onclick="quickSearch('線束')">📐 AutoCAD 汽車線束 / BOM</span>
      <span class="scen-tag" onclick="quickSearch('外殼')">🛠️ PCB 外殼 / SolidWorks / 開模</span>
      <span class="scen-tag" onclick="quickSearch('黑客松')">🏆 黑客松破題 / 影片 / 交卷</span>
      <span class="scen-tag" onclick="quickSearch('幻覺')">🛡️ 防 AI 幻覺 / 證據查核</span>
      <span class="scen-tag" onclick="quickSearch('CAN')">🚗 車載 CAN-FD / STM32 / 馬達</span>
      <span class="scen-tag" onclick="quickSearch('新模組')">🧬 影片提煉 / 建新模組 / 共接</span>
      <span class="scen-tag" onclick="quickSearch('過河')">🌊 過河同步 / 免費大腦</span>
    </div>
  </section>

  <section class="domains-grid" id="domainsGrid"></section>

  <div class="stats-bar">
    <div id="resultSummary">載入中…</div>
    <div>提示：點擊藍色<b>「📋 觸發言」</b>即複製單詞；點擊<b>「🚀 複製派工句」</b>可複製完整指令句。</div>
  </div>

  <section class="skills-grid" id="skillsGrid"></section>
</main>

<div class="toast" id="copyToast">✅ 已複製！</div>

<script>
const DOMAINS = __DOMAINS_JSON__;
const SKILLS = __SKILLS_JSON__;

let activeDomain = 'ALL';
let onlyStarred = false;
let searchQuery = '';

const domMap = Object.fromEntries(DOMAINS.map(d => [d.id, d]));

function esc(s) {
  return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

function renderDomains() {
  const counts = {};
  for (const d of DOMAINS) counts[d.id] = 0;
  for (const s of SKILLS) {
    if (onlyStarred && !s.starred) continue;
    if (searchQuery && !matchQuery(s, searchQuery)) continue;
    counts[s.domain] = (counts[s.domain] || 0) + 1;
  }

  const grid = document.getElementById('domainsGrid');
  grid.innerHTML = DOMAINS.map(d => `
    <div class="domain-card ${activeDomain === d.id ? 'active' : ''}"
         style="--dom-color: ${d.color}"
         onclick="selectDomain('${d.id}')">
      <div class="dom-top">
        <span class="dom-icon-num">${d.icon} <span style="font-size:13px;opacity:0.75;">第 ${d.num} 類</span></span>
        <span class="dom-count">${counts[d.id] || 0} 顆</span>
      </div>
      <div class="dom-title">${esc(d.name)}</div>
      <div class="dom-desc">${esc(d.desc)}</div>
    </div>
  `).join('');
}

function matchQuery(s, q) {
  const hay = (s.title + ' ' + s.when + ' ' + s.slug + ' ' + s.mod_id + ' ' + s.triggers.join(' ') + ' ' + (domMap[s.domain]?.name || '')).toLowerCase();
  return q.split(/\s+/).every(tok => hay.includes(tok));
}

function renderSkills() {
  const filtered = SKILLS.filter(s => {
    if (activeDomain !== 'ALL' && s.domain !== activeDomain) return false;
    if (onlyStarred && !s.starred) return false;
    if (searchQuery && !matchQuery(s, searchQuery)) return false;
    return true;
  });

  // Put starred items first when browsing
  filtered.sort((a, b) => (Number(b.starred) - Number(a.starred)) || a.slug.localeCompare(b.slug));

  const domLabel = activeDomain === 'ALL' ? '全部七大類' : `${domMap[activeDomain].icon} ${domMap[activeDomain].name}`;
  document.getElementById('resultSummary').innerHTML =
    `目前顯示：<b>${domLabel}</b>${onlyStarred ? ' · <b>⭐ 常用主力</b>' : ''}${searchQuery ? ` · 關鍵字「<b>${esc(searchQuery)}</b>」` : ''} — 共 <b>${filtered.length}</b> 顆技能`;

  const grid = document.getElementById('skillsGrid');
  if (!filtered.length) {
    grid.innerHTML = `<div class="empty-box">找不到符合條件的技能，請點上方「🔄 顯示全部」或換個日常關鍵字試試！</div>`;
    return;
  }

  grid.innerHTML = filtered.map((s, idx) => {
    const d = domMap[s.domain] || DOMAINS[0];
    const fullCmd = `請啟動【${s.title} (${s.slug})】幫我執行：`;
    return `
      <article class="skill-card" style="--dom-color: ${d.color}">
        <div>
          <div class="card-head">
            <span class="dom-pill">${d.icon} ${esc(d.name)}</span>
            ${s.starred ? '<span class="star-badge">⭐ 常用主力</span>' : ''}
          </div>
          <div class="skill-title">${esc(s.title)}</div>
          <div class="skill-slug">${esc(s.slug)} · ${esc(s.mod_id)}</div>
        </div>

        <div class="when-box">
          <span class="when-lbl">⏰ 使用時機點（什麼時候叫它上場？）</span>
          ${esc(s.when)}
        </div>

        <div class="triggers-area">
          <div class="triggers-lbl">
            <span>🗣️ 點擊下方觸發言直接複製：</span>
            <button class="copy-cmd-btn" data-copy="${esc(fullCmd)}" onclick="copyTrigger(this, true)">🚀 複製派工句</button>
          </div>
          <div class="chips-wrap">
            ${s.triggers.map(t => `<button class="trig-chip" data-copy="${esc(t)}" onclick="copyTrigger(this, false)">📋 ${esc(t)}</button>`).join('')}
          </div>
        </div>
      </article>
    `;
  }).join('');
}

function selectDomain(domId) {
  activeDomain = (activeDomain === domId) ? 'ALL' : domId;
  renderDomains();
  renderSkills();
}

function toggleStarFilter() {
  onlyStarred = !onlyStarred;
  document.getElementById('starFilterBtn').classList.toggle('active-star', onlyStarred);
  renderDomains();
  renderSkills();
}

function resetAllFilters() {
  activeDomain = 'ALL';
  onlyStarred = false;
  searchQuery = '';
  document.getElementById('searchInput').value = '';
  document.getElementById('clearBtn').style.display = 'none';
  document.getElementById('starFilterBtn').classList.remove('active-star');
  renderDomains();
  renderSkills();
}

function quickSearch(kw) {
  const inp = document.getElementById('searchInput');
  inp.value = kw;
  searchQuery = kw.toLowerCase().trim();
  document.getElementById('clearBtn').style.display = searchQuery ? 'block' : 'none';
  activeDomain = 'ALL';
  onlyStarred = false;
  document.getElementById('starFilterBtn').classList.remove('active-star');
  renderDomains();
  renderSkills();
}

function clearSearch() {
  document.getElementById('searchInput').value = '';
  searchQuery = '';
  document.getElementById('clearBtn').style.display = 'none';
  renderDomains();
  renderSkills();
}

let toastTimer = null;
function showToast(msg) {
  const t = document.getElementById('copyToast');
  t.textContent = msg;
  t.classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => t.classList.remove('show'), 2200);
}

async function copyText(text) {
  try {
    await navigator.clipboard.writeText(text);
  } catch (e) {
    const ta = document.createElement('textarea');
    ta.value = text;
    ta.style.position = 'fixed';
    ta.style.opacity = '0';
    document.body.appendChild(ta);
    ta.select();
    document.execCommand('copy');
    document.body.removeChild(ta);
  }
  // If embedded inside Dojo Unified UI iframe, also notify parent composer!
  if (window.parent && window.parent !== window) {
    try { window.parent.postMessage({ type: 'DOJO_INSERT_TRIGGER', text }, '*'); } catch (_) {}
  }
}

async function copyTrigger(btn, isFullCmd) {
  const text = btn.getAttribute('data-copy') || '';
  await copyText(text);
  const orig = btn.innerHTML;
  btn.classList.add('copied');
  btn.innerHTML = '✓ 已複製！';
  showToast(`✅ 已複製${isFullCmd ? '派工指令' : '觸發言'}：「${text}」`);
  setTimeout(() => {
    btn.classList.remove('copied');
    btn.innerHTML = orig;
  }, 1200);
}

function toggleTheme() {
  const isLight = document.body.classList.toggle('light');
  document.getElementById('themeBtn').textContent = isLight ? '🌙 切換深色戰情版' : '☀️ 切換淺色閱讀版';
  try { localStorage.setItem('dojo_skills_theme', isLight ? 'light' : 'dark'); } catch (_) {}
}

document.getElementById('searchInput').addEventListener('input', e => {
  searchQuery = e.target.value.toLowerCase().trim();
  document.getElementById('clearBtn').style.display = searchQuery ? 'block' : 'none';
  renderDomains();
  renderSkills();
});

try {
  if (localStorage.getItem('dojo_skills_theme') === 'light') toggleTheme();
} catch (_) {}

renderDomains();
renderSkills();
</script>
</body>
</html>
"""


def build_html() -> pathlib.Path:
    skills = load_all_skills()
    star_count = sum(1 for s in skills if s["starred"])
    html = (
        HTML_TEMPLATE.replace("__TOTAL_COUNT__", str(len(skills)))
        .replace("__STAR_COUNT__", str(star_count))
        .replace("__DOMAINS_JSON__", json.dumps(DOMAINS, ensure_ascii=False))
        .replace("__SKILLS_JSON__", json.dumps(skills, ensure_ascii=False))
    )
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(html, encoding="utf-8")
    # Also save generator inside DOJO_DIR for easy future regeneration
    gen_copy = DOJO_DIR / "build_dojo_skills_atlas.py"
    this_file = pathlib.Path(__file__).resolve()
    if this_file != gen_copy.resolve():
        gen_copy.write_text(this_file.read_text(encoding="utf-8"), encoding="utf-8")
    print(f"[ATLAS-BUILT] {OUT_HTML} ({len(html):,} bytes | total={len(skills)} | starred={star_count})")
    for d in DOMAINS:
        c = sum(1 for s in skills if s["domain"] == d["id"])
        print(f"  - [{d['num']}] {d['name']} ({d['id']}): {c} skills")
    return OUT_HTML


if __name__ == "__main__":
    build_html()
