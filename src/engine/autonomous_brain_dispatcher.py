"""
AutonomousBrainDispatcher - Dual-Reflex Classifier (Module vs Skill)
Implementation derived from '隨時候命的指揮所小幫手.pdf'.
Features:
- Dual-reflex auto-classification:
  * Module: Tensor / Geometry / Rigidity / Memory Guard / Denoising
  * Skill: Workflow / SOP / Multi-step / Coordination / Collaboration
- Zero-meeting automatic shelf placement
"""

import re
from typing import Dict, Any, List

class AutonomousBrainDispatcher:
    def __init__(self):
        self.module_keywords = [
            "幾何", "剛體", "約束", "顯存", "去噪", "張量", "算子", "流形", "四元數", "動量",
            "kernel", "tensor", "geometry", "rigidity", "vram", "denoise", "quaternion", "latent"
        ]
        self.skill_keywords = [
            "流程", "sop", "協同", "規範", "交接", "部署", "多步驟", "管理", "外掛",
            "workflow", "pipeline", "skill", "coordination", "migration", "install", "guide"
        ]

    def classify_requirement(self, title: str, description: str) -> Dict[str, Any]:
        """Classify input requirement into MODULE or SKILL."""
        combined_text = f"{title} {description}".lower()

        module_score = sum(1 for k in self.module_keywords if k in combined_text)
        skill_score = sum(1 for k in self.skill_keywords if k in combined_text)

        category = "MODULE" if module_score >= skill_score else "SKILL"
        
        target_shelf = (
            "src/engine/ or src/guards/" if category == "MODULE"
            else "~/.gemini/config/skills/ or scripts/"
        )

        return {
            "title": title,
            "category": category,
            "module_score": module_score,
            "skill_score": skill_score,
            "target_shelf": target_shelf,
            "confidence": round(max(module_score, skill_score) / (module_score + skill_score + 1e-5), 2)
        }
