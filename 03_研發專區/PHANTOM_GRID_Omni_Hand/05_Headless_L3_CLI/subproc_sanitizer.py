# -*- coding: utf-8 -*-
"""
PHANToM GRID :: PG-MOD-OMNI-HAND (05_Headless_L3_CLI)
子行程防禦消毒器與安全執行管線
"""
import shlex
import subprocess
from typing import List, Dict, Any

class SubprocSanitizer:
    """
    Windows/Linux 子行程防撕裂與命令注入消毒器。
    天條：shell=False、參數列表傳遞、超時強制熔斷。
    """
    @staticmethod
    def sanitize_args(cmd_list: List[str]) -> List[str]:
        """清洗參數中潛在的非法跳脫字元"""
        sanitized = []
        for arg in cmd_list:
            clean_arg = arg.replace(";", "").replace("&", "").replace("|", "")
            sanitized.append(clean_arg)
        return sanitized

    @staticmethod
    def run_safe_process(cmd_list: List[str], timeout_sec: float = 10.0, mock_mode: bool = False) -> Dict[str, Any]:
        """安全啟動無頭子行程"""
        cleaned = SubprocSanitizer.sanitize_args(cmd_list)
        if mock_mode:
            return {
                "channel": "L3_HEADLESS_CLI",
                "status": "SUCCESS",
                "command": " ".join(cleaned),
                "exit_code": 0,
                "stdout": "[MOCK_HEADLESS] Process executed safely with shell=False.",
                "latency_ms": 15.4
            }

        try:
            res = subprocess.run(
                cleaned,
                shell=False,
                capture_output=True,
                text=True,
                timeout=timeout_sec
            )
            return {
                "channel": "L3_HEADLESS_CLI",
                "status": "SUCCESS" if res.returncode == 0 else "FAILED",
                "command": " ".join(cleaned),
                "exit_code": res.returncode,
                "stdout": res.stdout.strip(),
                "stderr": res.stderr.strip()
            }
        except subprocess.TimeoutExpired:
            return {
                "channel": "L3_HEADLESS_CLI",
                "status": "TIMEOUT",
                "error": f"Process exceeded {timeout_sec}s budget."
            }
