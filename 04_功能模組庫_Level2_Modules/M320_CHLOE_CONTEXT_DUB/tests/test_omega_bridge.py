"""Tests for v4.0-OMEGA bridge: real JSON-RPC 2.0 MCP server, SQLite WAL bus, and PG-MOD-32 deck export."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src", "engine"))

from mcp_wal_bridge import M320MCPServer, WALStateBus  # noqa: E402
from chloe_to_mod32_deck import run_chloe_to_mod32_deck  # noqa: E402


def sample_segments(n: int = 12):
    return [
        {
            "start_ms": i * 2000,
            "end_ms": i * 2000 + 1800,
            "speaker": "Daughter_10yo" if i % 2 == 0 else "Father_40yo",
            "listener": "Father_40yo" if i % 2 == 0 else "Daughter_10yo",
            "text": "The ASIL-D telemetry check is clean." if i != 5 else "Is that a pun, sir?",
        }
        for i in range(n)
    ]


class TestOmegaBridge(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="m320_omega_"))
        self.wal = WALStateBus(self.tmp / "bus.db")
        self.audit = str(self.tmp / "audit")
        self.mcp = M320MCPServer(wal_bus=self.wal, audit_dir=self.audit)

    def test1_wal_bus_mode_and_sse(self):
        self.assertEqual(self.wal.journal_mode, "wal")
        rec = self.wal.record_task("t1", "proj_a", "GREEN_SOLID", 12, 0, "ZDR_VERIFIED", "a" * 64)
        self.assertEqual(rec["task_id"], "t1")
        self.assertEqual(self.wal.get_task("t1")["hud_led"], "GREEN_SOLID")
        sse = self.wal.format_hud_sse_event(rec)
        self.assertTrue(sse.startswith("event: m320_status\ndata: "))
        self.assertTrue(sse.endswith("\n\n"))

    def test2_mcp_initialize_and_tools_list(self):
        init = self.mcp.handle_request({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
        self.assertEqual(init["result"]["serverInfo"]["name"], "phantom-m320-chloe-context-dub")
        tools = self.mcp.handle_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        names = {t["name"] for t in tools["result"]["tools"]}
        self.assertEqual(names, {"m320_translate_dub", "m320_export_mod32_deck", "m320_wal_status"})

    def test3_mcp_translate_call_and_wal_query(self):
        call = self.mcp.handle_request({
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {
                "name": "m320_translate_dub",
                "arguments": {
                    "project_name": "omega_demo",
                    "segments": sample_segments(12),
                    "ranks": {"Daughter_10yo": 1, "Father_40yo": 5},
                    "official_ascii_only": True,
                },
            },
        })
        self.assertFalse(call["result"]["isError"])
        body = json.loads(call["result"]["content"][0]["text"])
        self.assertEqual(body["result"]["zdr_status"], "ZDR_VERIFIED")
        self.assertEqual(body["task"]["project_name"], "omega_demo")

        status = self.mcp.handle_request({
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {"name": "m320_wal_status", "arguments": {"limit": 5}},
        })
        sbody = json.loads(status["result"]["content"][0]["text"])
        self.assertEqual(len(sbody["tasks"]), 1)

    def test4_chloe_to_mod32_real_10p_and_12p_decks(self):
        out10 = str(self.tmp / "deck_10p.html")
        r10 = run_chloe_to_mod32_deck(
            project_name="hack_demo",
            title="PHANToM M320 Global Context Dub",
            segments=sample_segments(12),
            output_html=out10,
            ranks={"Daughter_10yo": 1, "Father_40yo": 5},
            track="hackathon_10",
            skin="cyber_obsidian",
            audit_dir=self.audit,
            work_dir=str(self.tmp / "w10"),
        )
        self.assertEqual(r10["pages"], 10)
        self.assertTrue(os.path.exists(out10))
        html10 = Path(out10).read_text(encoding="utf-8")
        self.assertEqual(html10.count('class="slide"'), 10)
        self.assertIn("Daughter_10yo", html10)
        self.assertIn("WORM-CERT-", html10)

        out12 = str(self.tmp / "deck_12p.html")
        r12 = run_chloe_to_mod32_deck(
            project_name="biz_demo",
            title="PHANToM M320 Commercial Deck",
            segments=sample_segments(12),
            output_html=out12,
            ranks={"Daughter_10yo": 1, "Father_40yo": 5},
            track="commercial_12",
            skin="swiss_minimal",
            audit_dir=self.audit,
            work_dir=str(self.tmp / "w12"),
        )
        self.assertEqual(r12["pages"], 12)
        html12 = Path(out12).read_text(encoding="utf-8")
        self.assertEqual(html12.count('class="slide"'), 12)

    def test5_mcp_export_deck_tool(self):
        out_html = str(self.tmp / "mcp_deck.html")
        resp = self.mcp.handle_request({
            "jsonrpc": "2.0",
            "id": 5,
            "method": "tools/call",
            "params": {
                "name": "m320_export_mod32_deck",
                "arguments": {
                    "project_name": "mcp_deck",
                    "title": "MCP Exported Deck",
                    "segments": sample_segments(12),
                    "ranks": {"Daughter_10yo": 1, "Father_40yo": 5},
                    "track": "hackathon_10",
                    "output_html": out_html,
                },
            },
        })
        self.assertFalse(resp["result"]["isError"])
        self.assertTrue(os.path.exists(out_html))


if __name__ == "__main__":
    unittest.main(verbosity=2)
