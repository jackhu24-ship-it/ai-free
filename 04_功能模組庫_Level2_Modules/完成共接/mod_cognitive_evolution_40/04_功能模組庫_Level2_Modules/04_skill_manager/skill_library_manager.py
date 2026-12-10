# -*- coding: utf-8 -*-
"""
PHANToM Grid :: Cognitive Evolution 4.0
Drawer: 04_Modules / 04_skill_manager / Skill Library Manager (Voyager Paradigm)
Standard: ASIL-D Zero-Split-Brain x Voyager Autonomous Skill Synthesis
"""

import os
import json
import time
from typing import Dict, List, Any, Optional

class SkillLibraryManager:
    """
    Voyager-style lifelong code skill manager.
    Enables autonomous code invariant extraction, vector/tag retrieval,
    and persistent storage for lifelong learning reuse.
    """
    def __init__(self, storage_path: Optional[str] = None):
        self.storage_path = storage_path
        self.skills: Dict[str, Dict[str, Any]] = {}
        if self.storage_path and os.path.exists(self.storage_path):
            self.load()

    def register_skill(self, name: str, code: str, description: str, tags: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Registers an invariant code skill into the library.
        """
        if not name or not code:
            raise ValueError("Skill name and executable code are required.")

        entry = {
            "name": name,
            "code": code,
            "description": description,
            "tags": tags or [],
            "created_at": time.time(),
            "use_count": 0,
            "success_count": 0
        }
        self.skills[name] = entry
        if self.storage_path:
            self.persist()
        return entry

    def retrieve_skills(self, keyword: str) -> List[Dict[str, Any]]:
        """
        Retrieves skills matching the given keyword against name, tags, or description.
        """
        kw = keyword.lower()
        results = []
        for s in self.skills.values():
            if (kw in s["name"].lower() or 
                kw in s["description"].lower() or 
                any(kw in t.lower() for t in s["tags"])):
                results.append(s)
        return results

    def get_skill(self, name: str) -> Optional[Dict[str, Any]]:
        return self.skills.get(name)

    def execute_skill(self, name: str, context: Optional[Dict[str, Any]] = None) -> Any:
        """
        Executes a registered skill in an isolated local namespace.
        """
        skill = self.get_skill(name)
        if not skill:
            raise KeyError(f"Skill '{name}' not found in library.")

        local_scope: Dict[str, Any] = {"context": context or {}}
        try:
            exec(skill["code"], {}, local_scope)
            skill["use_count"] += 1
            skill["success_count"] += 1
            if self.storage_path:
                self.persist()
            return local_scope.get("result", local_scope)
        except Exception as e:
            skill["use_count"] += 1
            if self.storage_path:
                self.persist()
            raise RuntimeError(f"Execution of skill '{name}' failed: {e}") from e

    def list_all_skills(self) -> List[str]:
        return list(self.skills.keys())

    def persist(self):
        if not self.storage_path:
            return
        os.makedirs(os.path.dirname(os.path.abspath(self.storage_path)), exist_ok=True)
        with open(self.storage_path, "w", encoding="utf-8") as f:
            json.dump(self.skills, f, indent=2, ensure_ascii=False)

    def load(self):
        if not self.storage_path or not os.path.exists(self.storage_path):
            return
        try:
            with open(self.storage_path, "r", encoding="utf-8") as f:
                self.skills = json.load(f)
        except Exception:
            self.skills = {}
