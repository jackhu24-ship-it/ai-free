# -*- coding: utf-8 -*-
"""PHANToM Grid - MOD_72_RAPID_STRIKE: StrikeOrchestrator (Track B Execution Engine).

Manages 72-hour team configuration, 4-minute pitch script timeline, and deliverable governance.
"""

from typing import Dict


class StrikeOrchestrator:
    """Track B Execution Engine managing team configuration and pitch standards."""

    def __init__(self, team_members: int = 4):
        self.team_members = team_members
        self.roles_allocated = {
            "ai_engineer": False,
            "frontend_lead": False,
            "domain_expert": False,
            "pitch_lead": False,
        }

    def allocate_team(self, roles: Dict[str, str]) -> bool:
        """Validate if team roles match the championship winning standard."""
        for r in self.roles_allocated.keys():
            if r in roles and roles[r]:
                self.roles_allocated[r] = True
            else:
                self.roles_allocated[r] = False
        return all(self.roles_allocated.values())

    def get_pitch_script_matrix(self) -> Dict[str, str]:
        """Returns the precise 4-minute pitch script timeline matrix."""
        return {
            "00:00 - 00:30": "Problem Statement & Urgency (直擊痛點，為何現在非 AI 不可)",
            "00:30 - 02:30": "Golden Path Live Interactive Demo (展示正在運行的 Prototype)",
            "02:30 - 03:30": "Business Case, TAM & Revenue Model (市場規模、付費畫像與商業模式)",
            "03:30 - 04:00": "Spec-First Architecture & Roadmap (四圖一表架構底蘊與未來規劃)",
        }
