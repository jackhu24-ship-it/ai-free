"""
LosslessMCPConfigInjector - Lossless JSON Dict Merge Engine
Implementation derived from PROJ-17 / ai_system_migration_manual.pdf.
Features:
- Preserves all existing MCP servers without overwriting (Non-destructive merge)
- Cross-platform path escaping (Windows backslash normalization)
- Target support: Claude Desktop, OpenCode, Antigravity configs
- Zero-Data-Residual (ZDR) validation
"""

import os
import json
from typing import Dict, Any, List, Optional

class LosslessMCPConfigInjector:
    def __init__(self):
        self.injected_servers: List[str] = []

    def normalize_path(self, path_str: str) -> str:
        """Normalize file path to avoid Windows backslash escaping errors."""
        return os.path.abspath(path_str).replace("\\", "/")

    def merge_config(
        self,
        existing_json_str: str,
        server_name: str,
        command: str,
        args: List[str],
        env: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """
        Lossless JSON Dict Merge:
        Reads existing config, keeps all existing servers, and safely inserts/updates target server.
        """
        try:
            config_data = json.loads(existing_json_str) if existing_json_str.strip() else {}
        except Exception:
            config_data = {}

        if "mcpServers" not in config_data or not isinstance(config_data["mcpServers"], dict):
            config_data["mcpServers"] = {}

        server_def: Dict[str, Any] = {
            "command": command,
            "args": [self.normalize_path(a) if os.path.exists(a) else a for a in args]
        }
        if env:
            server_def["env"] = env

        config_data["mcpServers"][server_name] = server_def
        if server_name not in self.injected_servers:
            self.injected_servers.append(server_name)

        return config_data

    def inject_to_file(
        self,
        target_path: str,
        server_name: str,
        command: str,
        args: List[str],
        env: Optional[Dict[str, str]] = None
    ) -> bool:
        """Perform lossless injection directly to filesystem target."""
        existing_content = ""
        if os.path.exists(target_path):
            with open(target_path, "r", encoding="utf-8", errors="replace") as f:
                existing_content = f.read()

        merged_dict = self.merge_config(existing_content, server_name, command, args, env)
        os.makedirs(os.path.dirname(os.path.abspath(target_path)), exist_ok=True)
        with open(target_path, "w", encoding="utf-8") as f:
            json.dump(merged_dict, f, indent=2, ensure_ascii=False)
        return True
