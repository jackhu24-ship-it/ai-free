#!/usr/bin/env python3
import json
import sys
from pathlib import Path
import numpy as np

from module_kernel import MODULE_ID
from pipeline_integration import register_to_orchestrator
from telemetry_bridge import TelemetryAndObsidianBridge
from usd_exporter import ZeroDepUSDAExporter

MOD_DIR = Path(__file__).resolve().parent
REG = {}
ADAPTER = register_to_orchestrator(REG, spec_path=MOD_DIR / "task_spec.yaml", audit_log_path=str(MOD_DIR / "zdr_audit_trail.jsonl"))
BRIDGE = TelemetryAndObsidianBridge(MODULE_ID, MOD_DIR / "telemetry_7inch_hud.json", Path(r"G:\我的雲端硬碟\260803_opencode\03_Obsidian_Dashboard"))

def _send(msg: dict) -> None:
    sys.stdout.write(json.dumps(msg, ensure_ascii=False) + "\n")
    sys.stdout.flush()

def main() -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except Exception:
            continue
        rid, method = req.get("id"), req.get("method", "")
        if method == "initialize":
            _send({"jsonrpc": "2.0", "id": rid, "result": {"protocolVersion": "2024-11-05", "capabilities": {"tools": {}}, "serverInfo": {"name": MODULE_ID, "version": "3.0.0"}}})
        elif method == "tools/list":
            _send({"jsonrpc": "2.0", "id": rid, "result": {"tools": [{"name": "run_step", "description": f"Run {MODULE_ID} step", "inputSchema": {"type": "object", "properties": {"step_ratio": {"type": "number"}}}}]}})
        elif method == "tools/call":
            args = req.get("params", {}).get("arguments", {})
            res = ADAPTER.step_hook(np.full((1, 16, 3), 0.35, dtype=np.float32), np.zeros((256, 3), dtype=np.float32), float(args.get("step_ratio", 0.0)))
            hud = BRIDGE.emit(res, ADAPTER.kernel.vram_guard.current_usage_gb())
            _send({"jsonrpc": "2.0", "id": rid, "result": {"content": [{"type": "text", "text": json.dumps(hud, ensure_ascii=False)}]}})

if __name__ == "__main__":
    main()
