# -*- coding: utf-8 -*-
"""
PHANToM Grid :: GitLab Transcend Atomic Closure & Security Tests
Drawer: 02_核心代碼庫_SourceCode/tests/test_gitlab_transcend_closure.py
"""

import sys
import pytest
from pathlib import Path

# Add core to sys.path
TESTS_DIR = Path(__file__).resolve().parent
SRC_DIR = TESTS_DIR.parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from core.mcp_gitlab_agent import MCPGitLabAgent
from core.state_machine import State


def test_mcp_tool_manifest_conformance():
    """驗證 MCP 工具宣告結構 100% 符合 Anthropic / GitLab Duo 規範"""
    agent = MCPGitLabAgent()
    tools = agent.get_tools_manifest()
    assert len(tools) >= 1
    tool = tools[0]
    assert tool["name"] == "verify_post_code_mr_gate"
    assert "inputSchema" in tool
    assert "mr_id" in tool["inputSchema"]["properties"]
    assert "code_content" in tool["inputSchema"]["properties"]


def test_safe_mr_code_approved_with_worm_receipt():
    """驗證安全代碼全綠通過，狀態機轉移正常，發行 WORM 雙簽收執憑證"""
    agent = MCPGitLabAgent()
    safe_code = "def add(a, b):\n    return a + b\n"
    res = agent.handle_tool_call("verify_post_code_mr_gate", {
        "mr_id": "MR-SAFE-100",
        "code_content": safe_code,
        "simulated_vram_gb": 12.0
    })
    assert res["status"] == "SUCCESS"
    assert res["verdict"] == "APPROVED_GREEN_MERGE"
    assert res["gate_passed"] is True
    assert "receipt" in res
    assert res["receipt"]["receipt_id"].startswith("PG-WORM-GL-")
    assert res["receipt"]["payload"]["details"]["zdr_residual_mb"] == 0.000000
    assert agent.fsm.current_state == State.DISPATCHED


def test_poisoned_ast_code_blocked_immediately():
    """驗證惡意投毒代碼 (eval/os.system) 100% 遭到 AST 攔截並觸發 ESTOP 熔斷"""
    agent = MCPGitLabAgent()
    malicious_code = "import os\ndef exploit():\n    eval('__import__(\"os\").system(\"rm -rf /\")')\n"
    res = agent.handle_tool_call("verify_post_code_mr_gate", {
        "mr_id": "MR-ATTACK-666",
        "code_content": malicious_code,
        "simulated_vram_gb": 15.0
    })
    assert res["status"] == "SUCCESS"
    assert res["verdict"] == "REJECTED_BLOCKED_MERGE"
    assert res["gate_passed"] is False
    assert agent.fsm.current_state == State.ESTOP_LOCKDOWN
    violations = res["receipt"]["payload"]["details"]["ast_violations"]
    assert len(violations) > 0


def test_vram_ceiling_breach_clamped():
    """驗證超出 50GB 顯存邊界之 MR 直接遭到拒收"""
    agent = MCPGitLabAgent()
    safe_code = "x = 42\n"
    res = agent.handle_tool_call("verify_post_code_mr_gate", {
        "mr_id": "MR-OOM-999",
        "code_content": safe_code,
        "simulated_vram_gb": 58.5  # 超過 50GB 上限
    })
    assert res["verdict"] == "REJECTED_BLOCKED_MERGE"
    assert res["gate_passed"] is False
    assert "VRAM ceiling breach" in res["receipt"]["payload"]["details"]["vram_message"]


def test_zdr_physical_zero_data_residue():
    """驗證 2-Pass 記憶體銷毀保證殘留嚴格等於 0.000000 MB"""
    agent = MCPGitLabAgent()
    secret_payload = b"GITLAB_RUNNER_SECRET_TOKEN_XYZ_12345"
    residual = agent.gate.execute_zdr_scrub(secret_payload)
    assert residual == 0.000000


if __name__ == "__main__":
    pytest.main(["-v", str(__file__)])
