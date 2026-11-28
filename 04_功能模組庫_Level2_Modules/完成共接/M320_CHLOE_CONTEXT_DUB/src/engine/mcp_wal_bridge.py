"""M320 v4.0-OMEGA Bridge: Real JSON-RPC 2.0 Stdio MCP Server + SQLite WAL State Bus + HUD SSE formatter.

Run as MCP server:
    python src/engine/mcp_wal_bridge.py --mcp
"""
from __future__ import annotations
import json
import os
import sqlite3
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from hud_m320_route import run_one_click  # noqa: E402
from m320_ss_runner import M320SSContextEngine, PersistentContextMemory  # noqa: E402

MODULE_ROOT = Path(HERE).resolve().parents[1]
DEFAULT_WAL_DB = MODULE_ROOT / "assets" / "m320_wal_bus.db"
DEFAULT_AUDIT_DIR = MODULE_ROOT / "assets" / "audit_receipts"


class WALStateBus:
    """SQLite WAL state bus for cross-process HUD / MCP telemetry synchronization."""

    def __init__(self, db_path: Path | str = DEFAULT_WAL_DB):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with self._conn() as conn:
            mode = conn.execute("PRAGMA journal_mode=WAL;").fetchone()[0]
            self.journal_mode = str(mode).lower()
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS m320_tasks (
                    task_id TEXT PRIMARY KEY,
                    project_name TEXT NOT NULL,
                    hud_led TEXT NOT NULL,
                    total_segments INTEGER NOT NULL,
                    gated_count INTEGER NOT NULL,
                    zdr_status TEXT NOT NULL,
                    zdr_sha256 TEXT NOT NULL,
                    deck_path TEXT DEFAULT '',
                    updated_at REAL NOT NULL
                );
                """
            )

    def _conn(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path), timeout=10.0)
        conn.row_factory = sqlite3.Row
        return conn

    def record_task(
        self,
        task_id: str,
        project_name: str,
        hud_led: str,
        total_segments: int,
        gated_count: int,
        zdr_status: str,
        zdr_sha256: str,
        deck_path: str = "",
    ) -> Dict[str, Any]:
        ts = time.time()
        with self._conn() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO m320_tasks
                (task_id, project_name, hud_led, total_segments, gated_count,
                 zdr_status, zdr_sha256, deck_path, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?);
                """,
                (task_id, project_name, hud_led, total_segments, gated_count,
                 zdr_status, zdr_sha256, deck_path, ts),
            )
        return self.get_task(task_id) or {}

    def get_task(self, task_id: str) -> Optional[Dict[str, Any]]:
        with self._conn() as conn:
            row = conn.execute("SELECT * FROM m320_tasks WHERE task_id = ?;", (task_id,)).fetchone()
            return dict(row) if row else None

    def list_recent(self, limit: int = 10) -> List[Dict[str, Any]]:
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT * FROM m320_tasks ORDER BY updated_at DESC LIMIT ?;", (limit,)
            ).fetchall()
            return [dict(r) for r in rows]

    @staticmethod
    def format_hud_sse_event(task_record: Dict[str, Any]) -> str:
        """Format a task state record as a Server-Sent Events (SSE) frame for :9091/hud."""
        payload = json.dumps(task_record, ensure_ascii=False)
        return f"event: m320_status\ndata: {payload}\n\n"


MCP_TOOLS = [
    {
        "name": "m320_translate_dub",
        "description": "Run M320 Pass-1 global context graph + Pass-2 register-damped subtitle pipeline, record state to WAL bus, and execute ZDR wipe.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_name": {"type": "string"},
                "segments": {"type": "array", "items": {"type": "object"}},
                "ranks": {"type": "object"},
                "glossary": {"type": "object"},
                "official_ascii_only": {"type": "boolean", "default": True},
            },
            "required": ["project_name", "segments"],
        },
    },
    {
        "name": "m320_export_mod32_deck",
        "description": "Run M320 pipeline and compile its context graph, register matrix, and WORM receipt into a strict 10p/12p PG-MOD-32 HTML/PDF deck.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_name": {"type": "string"},
                "title": {"type": "string"},
                "segments": {"type": "array", "items": {"type": "object"}},
                "ranks": {"type": "object"},
                "track": {"type": "string", "enum": ["hackathon_10", "commercial_12"], "default": "hackathon_10"},
                "skin": {"type": "string", "default": "cyber_obsidian"},
                "output_html": {"type": "string"},
            },
            "required": ["project_name", "title", "segments", "output_html"],
        },
    },
    {
        "name": "m320_wal_status",
        "description": "Query recent M320 task executions and HUD LED states from the SQLite WAL state bus.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "task_id": {"type": "string"},
                "limit": {"type": "integer", "default": 5},
            },
        },
    },
]


class M320MCPServer:
    """Minimal, spec-compliant JSON-RPC 2.0 Stdio MCP server for PG-MOD-48 / M320."""

    def __init__(self, wal_bus: Optional[WALStateBus] = None, audit_dir: Optional[str] = None):
        self.wal = wal_bus or WALStateBus()
        self.audit_dir = audit_dir or str(DEFAULT_AUDIT_DIR)

    def handle_request(self, msg: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        req_id = msg.get("id")
        method = msg.get("method", "")
        params = msg.get("params") or {}

        if method == "notifications/initialized":
            return None

        if method == "initialize":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "phantom-m320-chloe-context-dub", "version": "4.0.0"},
                },
            }

        if method == "tools/list":
            return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": MCP_TOOLS}}

        if method == "tools/call":
            name = params.get("name", "")
            args = params.get("arguments") or {}
            try:
                data = self._dispatch_tool(name, args)
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "content": [{"type": "text", "text": json.dumps(data, ensure_ascii=False)}],
                        "isError": False,
                    },
                }
            except Exception as exc:
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "content": [{"type": "text", "text": json.dumps({"error": str(exc)})}],
                        "isError": True,
                    },
                }

        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": -32601, "message": f"Method not found: {method}"},
        }

    def _dispatch_tool(self, name: str, args: Dict[str, Any]) -> Dict[str, Any]:
        if name == "m320_translate_dub":
            res = run_one_click(
                project_name=args["project_name"],
                segments=args["segments"],
                official_ascii_only=args.get("official_ascii_only", True),
                ranks=args.get("ranks"),
                glossary=args.get("glossary"),
                audit_dir=self.audit_dir,
            )
            task_id = f"m320_{args['project_name']}_{res['zdr_sha256'][:8]}"
            rec = self.wal.record_task(
                task_id=task_id,
                project_name=args["project_name"],
                hud_led=res["hud_border_led"],
                total_segments=res["total_segments"],
                gated_count=len(res["human_gate_amber_queue"]),
                zdr_status=res["zdr_status"],
                zdr_sha256=res["zdr_sha256"],
            )
            return {"task": rec, "hud_sse": self.wal.format_hud_sse_event(rec), "result": res}

        if name == "m320_export_mod32_deck":
            from chloe_to_mod32_deck import run_chloe_to_mod32_deck
            out = run_chloe_to_mod32_deck(
                project_name=args["project_name"],
                title=args["title"],
                segments=args["segments"],
                output_html=args["output_html"],
                ranks=args.get("ranks"),
                track=args.get("track", "hackathon_10"),
                skin=args.get("skin", "cyber_obsidian"),
                audit_dir=self.audit_dir,
            )
            task_id = f"deck_{args['project_name']}_{out['zdr_sha256'][:8]}"
            rec = self.wal.record_task(
                task_id=task_id,
                project_name=args["project_name"],
                hud_led=out["hud_border_led"],
                total_segments=out["total_segments"],
                gated_count=out["gated_count"],
                zdr_status=out["zdr_status"],
                zdr_sha256=out["zdr_sha256"],
                deck_path=out["deck_html"],
            )
            return {"task": rec, "deck": out}

        if name == "m320_wal_status":
            if args.get("task_id"):
                return {"task": self.wal.get_task(args["task_id"])}
            return {"journal_mode": self.wal.journal_mode, "tasks": self.wal.list_recent(args.get("limit", 5))}

        raise ValueError(f"Unknown tool: {name}")

    def serve_stdio(self) -> None:
        for line in sys.stdin:
            line = line.strip()
            if not line:
                continue
            try:
                msg = json.loads(line)
            except json.JSONDecodeError as exc:
                resp = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(exc)}}
            else:
                resp = self.handle_request(msg)
            if resp is not None:
                sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
                sys.stdout.flush()


if __name__ == "__main__":
    if "--mcp" in sys.argv:
        M320MCPServer().serve_stdio()
    else:
        bus = WALStateBus()
        print(json.dumps({"status": "WAL_READY", "journal_mode": bus.journal_mode, "recent": bus.list_recent(5)}, indent=2))
