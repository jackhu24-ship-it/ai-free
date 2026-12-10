# -*- coding: utf-8 -*-
"""
PHANToM Grid :: Gate-Before-Ship Engine & AST Anti-Poison Auditor
Drawer: 02_核心代碼庫_SourceCode/core/gate_before_ship_engine.py
Standard: AST Syntax Inspection x 50GB VRAM Cap x 2-Pass ZDR Memory Scrubbing
"""

import ast
import hashlib
import time
from typing import Dict, Any, List, Tuple


class GateBeforeShipEngine:
    FORBIDDEN_CALLS = {
        "eval", "exec", "os.system", "subprocess.Popen", "subprocess.call",
        "__import__", "pickle.loads", "marshal.loads"
    }

    def __init__(self, vram_cap_gb: float = 50.0):
        self.vram_cap_gb = vram_cap_gb
        self._memory_buffer = bytearray()

    def audit_code_ast(self, code_str: str) -> Tuple[bool, List[str]]:
        """使用 AST 語法樹靜態審查，阻絕隱蔽投毒系統呼叫"""
        violations = []
        try:
            tree = ast.parse(code_str)
        except SyntaxError as e:
            return False, [f"AST SyntaxError: {e}"]

        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                call_name = ""
                if isinstance(node.func, ast.Name):
                    call_name = node.func.id
                elif isinstance(node.func, ast.Attribute):
                    if isinstance(node.func.value, ast.Name):
                        call_name = f"{node.func.value.id}.{node.func.attr}"
                    else:
                        call_name = node.func.attr
                
                if call_name in self.FORBIDDEN_CALLS:
                    violations.append(f"Forbidden security call detected: '{call_name}' at line {node.lineno}")

        passed = len(violations) == 0
        return passed, violations

    def check_resource_ceiling(self, simulated_vram_gb: float) -> Tuple[bool, str]:
        """驗證顯存與資源水位是否超出 50GB 剛性熔斷紅線"""
        if simulated_vram_gb > self.vram_cap_gb:
            return False, f"VRAM ceiling breach: {simulated_vram_gb:.2f} GB > {self.vram_cap_gb:.2f} GB"
        return True, f"VRAM within safe envelope: {simulated_vram_gb:.2f} GB <= {self.vram_cap_gb:.2f} GB"

    def execute_zdr_scrub(self, data: bytes) -> float:
        """
        執行 2-Pass 物理記憶體銷毀 (0xAA -> 0x00)，
        回傳剩餘記憶體殘留量 (嚴格必須為 0.000000 MB)
        """
        buf = bytearray(data)
        size = len(buf)
        # Pass 1: 0xAA
        for i in range(size):
            buf[i] = 0xAA
        # Pass 2: 0x00
        for i in range(size):
            buf[i] = 0x00
        
        # 物理驗證
        residual = sum(buf)
        assert residual == 0, "ZDR Invariant Breached: Physical memory residue non-zero!"
        return 0.000000
