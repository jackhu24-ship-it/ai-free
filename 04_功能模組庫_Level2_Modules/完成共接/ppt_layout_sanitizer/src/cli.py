"""CLI & Stdio JSON-RPC 2.0 MCP Server for PG-MOD-53-PPT-LAYOUT-SANITIZER (v10.0.0-SS-ULTIMATE)."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.engine.layout_sanitizer import stamp_automotive_compliance_chrome  # noqa: E402
from src.engine.motion_deck_bridge import (  # noqa: E402
    build_dual_output_motion_package,
    strip_cjk_font_charset_hints,
)
from src.kernels.pptx_hygiene_kernel import (  # noqa: E402
    evaluate_hitl_gate,
    push_hud_telemetry,
    resolve_dynamic_theme_wcag,
)
from src.runner import PPTLayoutSanitizerRunner  # noqa: E402


def handle_mcp_request(req: Dict[str, Any]) -> Dict[str, Any]:
    """Handle one JSON-RPC 2.0 MCP request (initialize / tools/list / tools/call)."""
    rid = req.get("id")
    method = req.get("method", "")
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": rid,
            "result": {
                "protocolVersion": "2024-11-05",
                "serverInfo": {"name": "pg-mod-53-ppt-layout-sanitizer", "version": "11.0.0-MOTION-DUAL-OUTPUT"},
                "capabilities": {"tools": {}},
            },
        }
    if method == "tools/list":
        return {
            "jsonrpc": "2.0",
            "id": rid,
            "result": {
                "tools": [
                    {
                        "name": "sanitize_pptx",
                        "description": "Sanitize a .pptx deck (EP01-EP08 + optional AUTO09 ASIL-D chrome + 3-Pass ZDR)",
                        "inputSchema": {
                            "type": "object",
                            "properties": {
                                "input_pptx": {"type": "string"},
                                "output_pptx": {"type": "string"},
                                "skin": {"type": "string"},
                                "auto09": {"type": "boolean"},
                                "confidence": {"type": "number"},
                            },
                            "required": ["input_pptx", "output_pptx"],
                        },
                    },
                    {
                        "name": "resolve_theme",
                        "description": "Resolve preset or dynamic HSL WCAG >= 4.5:1 theme for any topic",
                        "inputSchema": {
                            "type": "object",
                            "properties": {"topic": {"type": "string"}},
                            "required": ["topic"],
                        },
                    },
                    {
                        "name": "build_motion_dual_output",
                        "description": "Single-source dual output: Track B HyperFrames motion project + Track A 16:9 .pptx",
                        "inputSchema": {
                            "type": "object",
                            "properties": {
                                "slides_spec": {"type": "array"},
                                "out_dir": {"type": "string"},
                            },
                            "required": ["slides_spec", "out_dir"],
                        },
                    },
                    {
                        "name": "strip_cjk_fonts",
                        "description": "Audit or strip CJK charset/pitchFamily hints from a .pptx to prevent tofu boxes",
                        "inputSchema": {
                            "type": "object",
                            "properties": {
                                "pptx_path": {"type": "string"},
                                "check_only": {"type": "boolean"},
                            },
                            "required": ["pptx_path"],
                        },
                    },
                ]
            },
        }
    if method == "tools/call":
        params = req.get("params", {})
        tname = params.get("name", "")
        args = params.get("arguments", {})
        if tname == "resolve_theme":
            out = resolve_dynamic_theme_wcag(str(args.get("topic", "swiss_editorial")))
            return {"jsonrpc": "2.0", "id": rid, "result": {"content": [{"type": "text", "text": json.dumps(out)}]}}
        if tname == "build_motion_dual_output":
            out = build_dual_output_motion_package(args["slides_spec"], args["out_dir"])
            return {"jsonrpc": "2.0", "id": rid, "result": {"content": [{"type": "text", "text": json.dumps(out)}]}}
        if tname == "strip_cjk_fonts":
            out = strip_cjk_font_charset_hints(args["pptx_path"], check_only=bool(args.get("check_only", False)))
            return {"jsonrpc": "2.0", "id": rid, "result": {"content": [{"type": "text", "text": json.dumps(out)}]}}
        if tname == "sanitize_pptx":
            gate = evaluate_hitl_gate(float(args.get("confidence", 0.99)))
            if gate == "HITL_APPROVAL_REQUIRED":
                return {
                    "jsonrpc": "2.0",
                    "id": rid,
                    "result": {"content": [{"type": "text", "text": json.dumps({"gate_status": gate})}]},
                }
            runner = PPTLayoutSanitizerRunner(audit_dir=ROOT / "assets" / "audit_receipts", skin=args.get("skin"))
            res = runner.run(args["input_pptx"], args["output_pptx"])
            if args.get("auto09"):
                res["auto09_stamp"] = stamp_automotive_compliance_chrome(args["output_pptx"], args["output_pptx"])
            return {"jsonrpc": "2.0", "id": rid, "result": {"content": [{"type": "text", "text": json.dumps({"gate_status": gate, "zdr": res["governance"]["zdr"]})}]}}
    return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": f"Unknown method: {method}"}}


def serve_mcp_stdio() -> int:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        resp = handle_mcp_request(json.loads(line))
        sys.stdout.write(json.dumps(resp) + "\n")
        sys.stdout.flush()
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="PG-MOD-53 .pptx Sanitizer, AUTO09 Stamper & Stdio MCP Server")
    parser.add_argument("--mcp", action="store_true", help="Run as JSON-RPC 2.0 Stdio MCP server")
    parser.add_argument("input_pptx", nargs="?", help="Path to source .pptx file")
    parser.add_argument("output_pptx", nargs="?", help="Path to sanitized output .pptx file")
    parser.add_argument("--skin", default=None, choices=["swiss_editorial", "cyber_obsidian", "titanium_luxury", "forest_esg"])
    parser.add_argument("--auto09", action="store_true", help="Stamp ISO 26262 ASIL-D / ASPICE compliance header & footer")
    parser.add_argument("--baseline", default="v1.0-FROZEN")
    parser.add_argument("--hud-push", action="store_true", help="Push telemetry to 7-inch HUD (:9090)")
    args = parser.parse_args()

    if args.mcp:
        return serve_mcp_stdio()
    if not args.input_pptx or not args.output_pptx:
        parser.error("input_pptx and output_pptx are required unless --mcp is set")

    runner = PPTLayoutSanitizerRunner(audit_dir=ROOT / "assets" / "audit_receipts", skin=args.skin)
    res = runner.run(args.input_pptx, args.output_pptx)
    if args.auto09:
        res["auto09_stamp"] = stamp_automotive_compliance_chrome(
            args.output_pptx, args.output_pptx, baseline=args.baseline, skin=args.skin or "swiss_editorial"
        )
    if args.hud_push:
        push_hud_telemetry({"module": "PG-MOD-53", "status": "PASS", "zdr": res["governance"]["zdr"]})
    print(json.dumps({"status": "PASS", "output": args.output_pptx, "zdr": res["governance"]["zdr"]}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
