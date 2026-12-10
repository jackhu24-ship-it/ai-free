# -*- coding: utf-8 -*-
"""Tool Binding Matrix - API Schema Interceptor & Whitelist Enforcer.

Strips disallowed tools at schema dispatch level so that unauthorized calls
fail immediately with ToolNotFound / SchemaViolation.
"""

import yaml
from pathlib import Path
from typing import Dict, List, Any, Optional

class ToolBindingMatrix:
    def __init__(self, config_path: Optional[str] = None):
        if not config_path:
            config_path = str(Path(__file__).parent.parent / "config" / "role_policy_whitelist.yaml")
        self.config_path = Path(config_path)
        self.policies = self._load_policy()

    def _load_policy(self) -> Dict[str, Any]:
        if not self.config_path.exists():
            return {}
        with open(self.config_path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f) or {}

    def get_role_policy(self, role_key: str) -> Dict[str, Any]:
        roles = self.policies.get("roles", {})
        if role_key not in roles:
            raise ValueError(f"Role '{role_key}' not defined in policy whitelist.")
        return roles[role_key]

    def filter_tool_definitions(self, role_key: str, all_tools: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Filters a list of tool definitions/schemas, excluding any tool not on whitelist."""
        policy = self.get_role_policy(role_key)
        whitelist = set(policy.get("allowed_tools", []))
        
        filtered = []
        for tool in all_tools:
            # Support multiple schema formats (Antigravity/OpenAI/FastMCP)
            t_name = tool.get("name") or tool.get("function", {}).get("name")
            if t_name in whitelist:
                filtered.append(tool)
        return filtered

    def intercept_invocation(self, role_key: str, tool_name: str, args: Optional[Dict[str, Any]] = None) -> bool:
        """Physical interceptor checking whether tool invocation is permitted.
        
        Raises PermissionError if tool is blocked or not whitelisted.
        """
        policy = self.get_role_policy(role_key)
        allowed = set(policy.get("allowed_tools", []))
        blocked = set(policy.get("blocked_tools", []))

        if tool_name in blocked or tool_name not in allowed:
            raise PermissionError(
                f"[PG-MOD-77 HARD-INTERCEPT] Role '{role_key}' is forbidden from invoking tool '{tool_name}'."
            )

        # Path-level inspection for writing tools
        if tool_name in ("write_doc", "write_file", "patch_file") and args:
            target_path = args.get("path") or args.get("Path") or ""
            writable = policy.get("writable_paths", [])
            if writable and not any(w in str(target_path).replace("\\", "/") for w in writable):
                raise PermissionError(
                    f"[PG-MOD-77 PATH-INTERCEPT] Role '{role_key}' cannot write outside allowed paths {writable}: {target_path}"
                )

        return True
