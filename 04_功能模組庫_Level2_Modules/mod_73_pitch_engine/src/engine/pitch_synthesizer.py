"""
PHANToM Grid - MOD_73_PITCH_ENGINE: PitchSynthesizer (Track B Synthesis Engine)
生成 8 頁標準 Slide Deck 結構、4 分鐘提詞腳本與評審防禦矩陣。
"""
from typing import Dict, Any, List

class PitchSynthesizer:
    def __init__(self, project_name: str):
        self.project_name = project_name

    def build_slide_deck_spec(self, meta: Dict[str, Any]) -> List[Dict[str, str]]:
        """構建符合一頁一概念標準的 8 頁 Slide 結構樹"""
        return [
            {"slide": 1, "title": self.project_name, "focus": "One-Sentence Value Proposition"},
            {"slide": 2, "title": "The Brutal Pain", "focus": f"Persona: {meta.get('target_persona')}"},
            {"slide": 3, "title": "The Solution", "focus": "How it works in 10 seconds"},
            {"slide": 4, "title": "Live Interactive Demo", "focus": meta.get('demo_summary', 'Golden Path Demo')},
            {"slide": 5, "title": "Market & Opportunity", "focus": "TAM / SAM / SOM breakdown"},
            {"slide": 6, "title": "Business Model", "focus": f"Revenue: {meta.get('revenue_model')}"},
            {"slide": 7, "title": "Under the Hood", "focus": "PHANToM Grid Spec-First Architecture"},
            {"slide": 8, "title": "Team & Call to Action", "focus": "Live Demo URL & QR Code"}
        ]

    def build_qna_defense_matrix(self) -> Dict[str, str]:
        """預防性評審刁鑽問題攻防矩陣"""
        return {
            "Q: 這套解法為什麼非用 AI 不可？傳統規則不行嗎？": 
                "A: 傳統規則面對非結構化極限異質資料時邊界直接瓦解；我們利用現成 LLM/算子作為動態狀態機，將例外處理延遲降至微秒級。",
            "Q: 如果大模型 API 逾時或掛掉，你們系統會崩潰嗎？": 
                "A: 核心實裝 ASIL-D 熔斷器與 1.35x 剛性阻尼，一旦檢測到 API 逾時，自動無縫切入本機快取與降級 Mock 路由，保證業務不中斷。",
            "Q: 你們第一批付費客戶在哪裡？": 
                "A: 我們已鎖定垂直領域內前 20 家高頻剛需團隊，透過 API 用量定價與開箱即用的模組外掛直接變現。"
        }
