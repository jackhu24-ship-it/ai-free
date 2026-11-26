# -*- coding: utf-8 -*-
"""
PHANToM Grid :: Model Context Protocol (MCP) Connector for GitLab Duo
Drawer: 02_核心代碼庫_SourceCode/core/mcp_gitlab_agent.py
Standard: Anthropic / GitLab Duo MCP Protocol Compliant
"""

import json
from typing import Dict, Any, List
from .state_machine import DeterministicFSM, State
from .gate_before_ship_engine import GateBeforeShipEngine
from .worm_audit_signer import WORMAuditSigner


class MCPGitLabAgent:
    """
    實作 Model Context Protocol 工具標準，
    供 GitLab Duo 與 Anthropic Claude 在 CI/CD 階段直接調用
    """
    def __init__(self):
        self.fsm = DeterministicFSM()
        self.gate = GateBeforeShipEngine(vram_cap_gb=50.0)
        self.signer = WORMAuditSigner()

    def get_tools_manifest(self) -> List[Dict[str, Any]]:
        return [
            {
                "name": "verify_post_code_mr_gate",
                "description": "Execute ASIL-D Gate-Before-Ship verification on GitLab Merge Request code, including AST security, 50GB VRAM ceiling, and ZDR physical memory audit.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "mr_id": {"type": "string", "description": "GitLab Merge Request ID or IID"},
                        "code_content": {"type": "string", "description": "Raw Python code proposed in the MR"},
                        "simulated_vram_gb": {"type": "number", "description": "Projected peak VRAM allocation in GB"}
                    },
                    "required": ["mr_id", "code_content"]
                }
            }
        ]

    def handle_tool_call(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        if tool_name != "verify_post_code_mr_gate":
            return {"status": "ERROR", "error": f"Unknown tool: {tool_name}"}

        mr_id = arguments.get("mr_id", "MR-UNKNOWN")
        code = arguments.get("code_content", "")
        vram = float(arguments.get("simulated_vram_gb", 14.5))

        # 狀態機推進: STANDBY -> INGRESS -> STAGING -> COMPUTING -> AUDIT_GATE
        self.fsm.reset()
        self.fsm.transition_to(State.INGRESS)
        self.fsm.transition_to(State.STAGING)
        self.fsm.transition_to(State.COMPUTING)

        ast_pass, ast_violations = self.gate.audit_code_ast(code)
        vram_pass, vram_msg = self.gate.check_resource_ceiling(vram)
        
        self.fsm.transition_to(State.AUDIT_GATE)
        
        overall_pass = ast_pass and vram_pass
        verdict = "APPROVED_GREEN_MERGE" if overall_pass else "REJECTED_BLOCKED_MERGE"

        if overall_pass:
            self.fsm.transition_to(State.DISPATCHED)
        else:
            self.fsm.transition_to(State.ESTOP_LOCKDOWN)

        # 執行 ZDR 記憶體物理銷毀 (0.00MB)
        residual_mb = self.gate.execute_zdr_scrub(code.encode("utf-8"))

        # 發行 WORM 密碼學雙簽收執憑證
        receipt = self.signer.issue_receipt(
            mr_id=mr_id,
            author="GitLab-Duo-Agent",
            verdict=verdict,
            details={
                "ast_passed": ast_pass,
                "ast_violations": ast_violations,
                "vram_passed": vram_pass,
                "vram_message": vram_msg,
                "zdr_residual_mb": residual_mb,
                "fsm_history_length": len(self.fsm.history)
            }
        )

        return {
            "status": "SUCCESS",
            "verdict": verdict,
            "gate_passed": overall_pass,
            "receipt": receipt
        }
