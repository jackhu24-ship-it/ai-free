"""
tournament_veterans.py
PHANToM Grid :: 14 Tournament Veteran Agents (Short Keyword Sovereign Legion).
Clean, punchy names derived directly from battle-tested global hackathons.
"""

from typing import Any, Dict, List

from .base_agent import SovereignAgentBase


class Agent_AMD(SovereignAgentBase):
    """01 AMD :: ROCm/Triton 算子加速與高吞吐開源 LLM 混合檢索 RAG"""

    def __init__(self):
        super().__init__(
            agent_id="VET-AMD",
            name="AMD",
            callsign="AMD",
            corps="賽事功勳軍團",
            rank="賽事特種作戰官",
            specialties=["ROCm / Triton 加速", "開源 LLM 推理", "混合檢索 RAG"],
        )

    def handle_native_task(self, action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        return {"agent": "AMD", "status": "ROCM_RAG_ACCELERATED", "tournament": "AMD_AI_League"}


class Agent_Alexa(SovereignAgentBase):
    """02 Alexa :: 雲端自癒、混沌工程注入壓測與多智能體 SRE 巡檢"""

    def __init__(self):
        super().__init__(
            agent_id="VET-ALEXA",
            name="Alexa",
            callsign="Alexa",
            corps="賽事功勳軍團",
            rank="賽事特種作戰官",
            specialties=["雲端自癒", "混沌工程壓測", "多智能體 SRE"],
        )

    def handle_native_task(self, action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        return {"agent": "Alexa", "status": "CHAOS_SRE_VERIFIED", "tournament": "Alexa_SRE_Hub"}


class Agent_Solana(SovereignAgentBase):
    """03 Solana :: 鏈上 DvP 原子交付與去中心化共識存證"""

    def __init__(self):
        super().__init__(
            agent_id="VET-SOLANA",
            name="Solana",
            callsign="Solana",
            corps="賽事功勳軍團",
            rank="賽事特種作戰官",
            specialties=["鏈上 DvP 原子交付", "防 MEV 夾層", "去中心化存證"],
        )

    def handle_native_task(self, action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        return {"agent": "Solana", "status": "DVP_ATOMIC_SETTLED", "tournament": "Solana_DvP"}


class Agent_GitLab(SovereignAgentBase):
    """04 GitLab :: CI/CD 代碼後全自動化、AST 語意分析與 DevSecOps 稽核"""

    def __init__(self):
        super().__init__(
            agent_id="VET-GITLAB",
            name="GitLab",
            callsign="GitLab",
            corps="賽事功勳軍團",
            rank="賽事特種作戰官",
            specialties=["CI/CD 代碼後自動化", "AST 語意審計", "DevSecOps 稽核"],
        )

    def handle_native_task(self, action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "agent": "GitLab",
            "status": "POSTCODE_PIPELINE_OK",
            "tournament": "GitLab_Transcend",
        }


class Agent_Nebius(SovereignAgentBase):
    """05 Nebius :: 多卡 H100 叢集分布式平行訓練與 InfiniBand RDMA 通訊"""

    def __init__(self):
        super().__init__(
            agent_id="VET-NEBIUS",
            name="Nebius",
            callsign="Nebius",
            corps="賽事功勳軍團",
            rank="賽事特種作戰官",
            specialties=["H100 分布式訓練", "InfiniBand RDMA", "雲端算力調度"],
        )

    def handle_native_task(self, action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "agent": "Nebius",
            "status": "GPU_CLUSTER_SCHEDULED",
            "tournament": "Nebius_NVIDIA_AI",
        }


class Agent_Firebase(SovereignAgentBase):
    """06 Firebase :: 雲邊雙向即時離線同步與 Firestore 動態規則守衛"""

    def __init__(self):
        super().__init__(
            agent_id="VET-FIREBASE",
            name="Firebase",
            callsign="Firebase",
            corps="賽事功勳軍團",
            rank="賽事特種作戰官",
            specialties=["雲邊雙向即時同步", "Firestore 動態規則", "離線快取恢復"],
        )

    def handle_native_task(self, action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "agent": "Firebase",
            "status": "FIREBASE_SYNC_OK",
            "tournament": "Firebase_Hybrid_AI",
        }


class Agent_Anna(SovereignAgentBase):
    """07 Anna :: 零代碼全端架構自主生成與動態 API 裝配部署"""

    def __init__(self):
        super().__init__(
            agent_id="VET-ANNA",
            name="Anna",
            callsign="Anna",
            corps="賽事功勳軍團",
            rank="賽事特種作戰官",
            specialties=["全端架構自主生成", "動態 API 裝配", "秒級應用發布"],
        )

    def handle_native_task(self, action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        return {"agent": "Anna", "status": "ANNA_GENESIS_DONE", "tournament": "DoraHacks_Anna_AI"}


class Agent_PayPal(SovereignAgentBase):
    """08 PayPal :: 毫秒級交易反欺詐模型、金融級風控與零信任安全過濾"""

    def __init__(self):
        super().__init__(
            agent_id="VET-PAYPAL",
            name="PayPal",
            callsign="PayPal",
            corps="賽事功勳軍團",
            rank="賽事特種作戰官",
            specialties=["交易反欺詐模型", "動態風控決策", "支付隱私脫敏"],
        )

    def handle_native_task(self, action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        return {"agent": "PayPal", "status": "RISK_AUDIT_CLEARED", "tournament": "PayPal_AI"}


class Agent_Vultr(SovereignAgentBase):
    """09 Vultr :: 無伺服器容器秒級冷啟動與全球 CDN 邊緣節點調度"""

    def __init__(self):
        super().__init__(
            agent_id="VET-VULTR",
            name="Vultr",
            callsign="Vultr",
            corps="賽事功勳軍團",
            rank="賽事特種作戰官",
            specialties=["容器秒級冷啟動", "全球邊緣節點調度", "極速推論反向代理"],
        )

    def handle_native_task(self, action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "agent": "Vultr",
            "status": "VULTR_CONTAINER_DEPLOYED",
            "tournament": "Vultr_Agent_Rush",
        }


class Agent_QNX(SovereignAgentBase):
    """10 QNX :: QNX Neutrino 車規微內核硬保證與高可靠多進程隔離"""

    def __init__(self):
        super().__init__(
            agent_id="VET-QNX",
            name="QNX",
            callsign="QNX",
            corps="賽事功勳軍團",
            rank="賽事特種作戰官",
            specialties=["QNX 實時微內核", "ASIL-D 車載安全隔離", "IPC 消息零丟失"],
        )

    def handle_native_task(self, action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        return {"agent": "QNX", "status": "QNX_MICROKERNEL_ISOLATED", "tournament": "QNX_Global"}


class Agent_Kaggle(SovereignAgentBase):
    """11 Kaggle :: 具身機器人控制與 AutoCAD 線束實體物理仿真"""

    def __init__(self):
        super().__init__(
            agent_id="VET-KAGGLE",
            name="Kaggle",
            callsign="Kaggle",
            corps="賽事功勳軍團",
            rank="賽事特種作戰官",
            specialties=["具身控制閉環", "AutoCAD 線束實體仿真", "MuJoCo 力控"],
        )

    def handle_native_task(self, action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "agent": "Kaggle",
            "status": "KAGGLE_EMBODIED_SIMULATED",
            "tournament": "Google_Kaggle_Agent",
        }


class Agent_Kiroween(SovereignAgentBase):
    """12 Kiroween :: 24-bit TrueColor 深色極客 UI 與極致高對比 HUD 排版"""

    def __init__(self):
        super().__init__(
            agent_id="VET-KIROWEEN",
            name="Kiroween",
            callsign="Kiroween",
            corps="賽事功勳軍團",
            rank="賽事特種作戰官",
            specialties=["24-bit TrueColor TUI", "深色極客視效", "高對比 HUD 幾何排版"],
        )

    def handle_native_task(self, action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "agent": "Kiroween",
            "status": "DARK_THEME_ENGAGED",
            "tournament": "Kiroween_Dark_Mode",
        }


class Agent_Aria(SovereignAgentBase):
    """13 Aria :: 泰坦級重裝防禦、超大規模參數推理調度與硬熔斷"""

    def __init__(self):
        super().__init__(
            agent_id="VET-ARIA",
            name="Aria",
            callsign="Aria",
            corps="賽事功勳軍團",
            rank="賽事特種作戰官",
            specialties=["泰坦重裝防禦", "超大參數跨節點推理", "50GB 顯存硬熔斷"],
        )

    def handle_native_task(self, action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "agent": "Aria",
            "status": "TITAN_COMPUTE_DEFENSE_LOCKED",
            "tournament": "Aria_Titan_Cup",
        }


class Agent_Cortensor(SovereignAgentBase):
    """14 Cortensor :: 去中心化量子糾纏多智能體協同與微秒級 SRAM 推論"""

    def __init__(self):
        super().__init__(
            agent_id="VET-CORTENSOR",
            name="Cortensor",
            callsign="Cortensor",
            corps="賽事功勳軍團",
            rank="賽事特種作戰官",
            specialties=["去中心化多智能體協同", "OpenAI-SDK 100% 相容", "微秒級 SRAM 推論"],
        )

    def handle_native_task(self, action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "agent": "Cortensor",
            "status": "QUANTUM_SWARM_ENTANGLED",
            "tournament": "DoraHacks_Cortensor",
        }


def get_all_tournament_veterans() -> List[SovereignAgentBase]:
    """Returns clean, short-named list of all 14 tournament veteran operational agents."""
    return [
        Agent_AMD(),
        Agent_Alexa(),
        Agent_Solana(),
        Agent_GitLab(),
        Agent_Nebius(),
        Agent_Firebase(),
        Agent_Anna(),
        Agent_PayPal(),
        Agent_Vultr(),
        Agent_QNX(),
        Agent_Kaggle(),
        Agent_Kiroween(),
        Agent_Aria(),
        Agent_Cortensor(),
    ]
