# -*- coding: utf-8 -*-
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "04_Gateway_L2_MCP"))
from fastmcp_server_master import FastMCPServerMaster

def test_fastmcp_master():
    mcp = FastMCPServerMaster()
    mcp.register_tool("test_tool", "Description", {"type": "object"})
    tools = mcp.list_tools()
    assert len(tools) == 1
    call_res = mcp.call_tool("test_tool", {"key": "val"})
    assert call_res["status"] == "SUCCESS"
    assert call_res["channel"] == "L2_MCP_GATEWAY"
