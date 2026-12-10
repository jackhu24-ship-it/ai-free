#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANTOM GRID :: DETERMINISTIC TOOL CORE (pg-agent)  (TASK-022, 18th weapon)
零幻覺自主智能體確定性工具調用內核

- Strongly-typed JSON-Schema-subset validator (bool != int, NaN/Inf rejected, depth-limited)
- Deterministic FSM: IDLE -> VALIDATING -> EXECUTING -> DONE | REJECTED | ERROR
- Tool Guard: unregistered tool, recursion depth, call budget, path traversal / symlink escape
- Determinism verifier (same input must give same output hash)
- Pure SVG execution timeline
- CLI: register, execute, verify, info
"""
import argparse
import hashlib
import json
import math
import os
import time
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

MAX_DEPTH = 16
MAX_STR = 1_000_000
_TYPES = {"string", "integer", "number", "boolean", "array", "object", "null"}


class ToolRejected(Exception):
    def __init__(self, code: str, detail: str = ""):
        super().__init__(f"{code}: {detail}")
        self.code, self.detail = code, detail


def _type_ok(v: Any, t: str) -> bool:
    if t == "boolean": return isinstance(v, bool)
    if t == "integer": return isinstance(v, int) and not isinstance(v, bool)
    if t == "number": return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)
    if t == "string": return isinstance(v, str)
    if t == "array": return isinstance(v, list)
    if t == "object": return isinstance(v, dict)
    if t == "null": return v is None
    return False


def check_schema(schema: Any, depth: int = 0) -> None:
    """Raise ValueError if the schema itself is malformed."""
    if depth > MAX_DEPTH or not isinstance(schema, dict):
        raise ValueError("schema must be an object within depth limit")
    t = schema.get("type")
    if t not in _TYPES:
        raise ValueError(f"unknown type {t!r}")
    for k, sub in schema.get("properties", {}).items():
        check_schema(sub, depth + 1)
    if "items" in schema:
        check_schema(schema["items"], depth + 1)
    for r in schema.get("required", []):
        if r not in schema.get("properties", {}):
            raise ValueError(f"required {r!r} not in properties")


def validate(value: Any, schema: dict, path: str = "$", depth: int = 0) -> None:
    if depth > MAX_DEPTH:
        raise ToolRejected("DEPTH_EXCEEDED", path)
    t = schema["type"]
    if not _type_ok(value, t):
        raise ToolRejected("TYPE_MISMATCH", f"{path} expected {t}, got {type(value).__name__}")
    if "enum" in schema and value not in schema["enum"]:
        raise ToolRejected("ENUM_VIOLATION", path)
    if t in ("integer", "number"):
        if "minimum" in schema and value < schema["minimum"]:
            raise ToolRejected("BELOW_MINIMUM", path)
        if "maximum" in schema and value > schema["maximum"]:
            raise ToolRejected("ABOVE_MAXIMUM", path)
    if t == "string":
        if len(value) > schema.get("maxLength", MAX_STR):
            raise ToolRejected("STRING_TOO_LONG", path)
        if "\x00" in value:
            raise ToolRejected("NULL_BYTE", path)
    if t == "array":
        if len(value) > schema.get("maxItems", 10_000):
            raise ToolRejected("ARRAY_TOO_LONG", path)
        for i, it in enumerate(value):
            if "items" in schema:
                validate(it, schema["items"], f"{path}[{i}]", depth + 1)
    if t == "object":
        props = schema.get("properties", {})
        for r in schema.get("required", []):
            if r not in value:
                raise ToolRejected("MISSING_REQUIRED", f"{path}.{r}")
        for k, v in value.items():
            if not isinstance(k, str):
                raise ToolRejected("BAD_KEY", path)
            if k not in props:
                if schema.get("additionalProperties", False) is False:
                    raise ToolRejected("UNKNOWN_PARAMETER", f"{path}.{k}")
                continue
            validate(v, props[k], f"{path}.{k}", depth + 1)


def safe_path(root: str, candidate: str) -> str:
    """Resolve candidate inside sandbox root; reject traversal & symlink escape."""
    if "\x00" in candidate:
        raise ToolRejected("PATH_TRAVERSAL", "null byte")
    root_real = os.path.realpath(root)
    full = os.path.realpath(os.path.join(root_real, candidate))
    try:
        inside = os.path.commonpath([root_real, full]) == root_real
    except ValueError:  # different drives
        inside = False
    if not inside:
        raise ToolRejected("PATH_TRAVERSAL", candidate)
    return full


class Tool:
    def __init__(self, name: str, schema: dict, fn: Callable[..., Any], path_params: Optional[List[str]] = None):
        check_schema(schema)
        if schema["type"] != "object":
            raise ValueError("tool schema must be an object")
        self.name, self.schema, self.fn = name, schema, fn
        self.path_params = path_params or []


class ToolCore:
    def __init__(self, sandbox_root: str = ".", max_calls: int = 1000, max_depth: int = 4):
        self.tools: Dict[str, Tool] = {}
        self.root = sandbox_root
        self.max_calls = max_calls
        self.max_depth = max_depth
        self.calls = 0
        self.depth = 0
        self.state = "IDLE"
        self.timeline: List[dict] = []

    def register(self, tool: Tool) -> None:
        if tool.name in self.tools:
            raise ValueError(f"duplicate tool {tool.name}")
        self.tools[tool.name] = tool

    def _log(self, name, status, code, t0):
        self.timeline.append({"tool": name, "status": status, "code": code,
                              "ms": round((time.perf_counter() - t0) * 1000, 4)})

    def execute(self, name: str, args: Any) -> Any:
        t0 = time.perf_counter()
        self.state = "VALIDATING"
        try:
            if self.calls >= self.max_calls:
                raise ToolRejected("CALL_BUDGET_EXHAUSTED", str(self.max_calls))
            if self.depth >= self.max_depth:
                raise ToolRejected("RECURSION_LIMIT", str(self.depth))
            if not isinstance(name, str) or name not in self.tools:
                raise ToolRejected("UNREGISTERED_TOOL", str(name)[:64])
            tool = self.tools[name]
            validate(args, tool.schema)
            args = dict(args)
            for p in tool.path_params:
                if p in args:
                    args[p] = safe_path(self.root, args[p])
        except ToolRejected as e:
            self.state = "REJECTED"
            self._log(str(name)[:64], "REJECTED", e.code, t0)
            raise
        self.calls += 1
        self.depth += 1
        self.state = "EXECUTING"
        try:
            out = tool.fn(**args)
        except ToolRejected as e:
            self.state = "REJECTED"
            self._log(name, "REJECTED", e.code, t0)
            raise
        except Exception as e:  # tool bug must not crash the core
            self.state = "ERROR"
            self._log(name, "ERROR", type(e).__name__, t0)
            raise ToolRejected("TOOL_ERROR", type(e).__name__)
        finally:
            self.depth -= 1
        self.state = "DONE"
        self._log(name, "OK", "-", t0)
        return out

    def verify_determinism(self, name: str, args: Any, runs: int = 3) -> bool:
        hashes = set()
        for _ in range(max(2, runs)):
            out = self.execute(name, args)
            hashes.add(hashlib.sha256(json.dumps(out, sort_keys=True, default=str).encode()).hexdigest())
        return len(hashes) == 1


def builtin_core(root: str = ".") -> ToolCore:
    core = ToolCore(root)
    core.register(Tool("add", {"type": "object", "properties": {"a": {"type": "number"}, "b": {"type": "number"}},
                                "required": ["a", "b"]}, lambda a, b: a + b))
    core.register(Tool("echo", {"type": "object", "properties": {"text": {"type": "string", "maxLength": 1000}},
                                 "required": ["text"]}, lambda text: text))
    core.register(Tool("read_text", {"type": "object", "properties": {"path": {"type": "string"}},
                                      "required": ["path"]},
                       lambda path: Path(path).read_text(encoding="utf-8", errors="replace")[:4096],
                       path_params=["path"]))
    return core


def generate_svg(core: ToolCore, output_path: str) -> str:
    out = Path(output_path); out.parent.mkdir(parents=True, exist_ok=True)
    rows = core.timeline[-12:] or [{"tool": "(no calls)", "status": "OK", "code": "-", "ms": 0.0}]
    mx = max(r["ms"] for r in rows) or 1.0
    bars = []
    for i, r in enumerate(rows):
        y = 130 + i * 38
        w = 40 + 600 * (r["ms"] / mx)
        col = "#10B981" if r["status"] == "OK" else "#EF4444"
        name = str(r["tool"]).replace("&", "&amp;").replace("<", "&lt;")
        bars.append(f'<text x="45" y="{y + 18}" fill="#E2E8F0" font-family="monospace" font-size="13">{name[:18]}</text>'
                    f'<rect x="230" y="{y}" width="{w:.1f}" height="24" rx="4" fill="{col}" fill-opacity="0.85"/>'
                    f'<text x="{240 + w:.1f}" y="{y + 17}" fill="#94A3B8" font-family="monospace" font-size="12">{r["status"]} {r["code"]} {r["ms"]}ms</text>')
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 650" width="1000" height="650">
<rect width="1000" height="650" fill="#050B14"/>
<rect x="25" y="20" width="950" height="70" rx="8" fill="#0A1324" stroke="#00E5FF" stroke-width="1.5"/>
<text x="50" y="52" fill="#00E5FF" font-family="sans-serif" font-weight="900" font-size="22">PHANTOM GRID :: DETERMINISTIC TOOL CORE (pg-agent)</text>
<text x="50" y="76" fill="#94A3B8" font-family="monospace" font-size="12">18TH SOVEREIGN WEAPON // STATE: {core.state} // CALLS: {core.calls}</text>
{''.join(bars)}
</svg>"""
    out.write_text(svg, encoding="utf-8")
    return str(out)


def _agent_interactive():
    import sys
    core = builtin_core(".")
    while True:
        print("""
請選擇 pg-agent 操作 (直接輸入數字 1-4，或按 Q 退出)：

  [1] 📋 檢視內建確定性工具註冊表 (register)
  [2] 🚀 執行工具調用示範 (execute echo)
  [3] 🔒 執行確定性雜湊一致性驗證 (verify)
  [4] 📊 產出工具調用拓撲 SVG 圖表 (svg)
  [Q] 🚪 退出選單
""", flush=True)
        try:
            c = input("👑 請輸入選項 [1-4/Q] > ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            return 0
        if c in ["q", "quit", "exit"]:
            print("已退出 pg-agent 控制台。", flush=True)
            return 0
        if not c:
            continue
        print(f"\n>>> [執行中] 正在啟動選項 [{c}]...", flush=True)
        if c in ["1", "r", "register", "info"]:
            print("[REGISTER] builtin tools:", ", ".join(core.tools), flush=True)
            for name, spec in core.tools.items():
                print(f"  - {name}: required={spec.get('required', [])}", flush=True)
        elif c in ["2", "e", "execute"]:
            res = core.execute("echo", {"text": "PHANTOM_GRID_SOVEREIGN_OK"})
            print("[EXECUTE] OK ->", json.dumps(res, ensure_ascii=False), flush=True)
        elif c in ["3", "v", "verify"]:
            ok = core.verify_determinism("echo", {"text": "VERIFY_OK"}, 3)
            print("[VERIFY]", "DETERMINISTIC (3/3 SHA-256 100% MATCH)" if ok else "NON-DETERMINISTIC", flush=True)
        elif c in ["4", "s", "svg"]:
            core.execute("echo", {"text": "SVG_TRACE"})
            out = generate_svg(core, "agent_tool_trace.svg")
            print("[SVG] 已生成:", out, flush=True)
        else:
            print(f"[⚠️ 提示] 未知選項 '{c}'，請輸入 1-4 或 Q。", flush=True)
        try:
            post = input("\n── ✅ 作業完成，以上為完整資料。按 Enter 返回主選單 (或輸入 Q 退出) ── ").strip().lower()
            if post in ["q", "quit", "exit"]:
                return 0
        except (EOFError, KeyboardInterrupt):
            return 0


def cli_main(argv=None):
    import sys
    if sys.platform == "win32":
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)
            sys.stderr.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)
        except Exception:
            pass
    p = argparse.ArgumentParser(description="PHANTOM GRID :: pg-agent")
    sp = p.add_subparsers(dest="cmd")
    r = sp.add_parser("register"); r.add_argument("--schema-file", help="validate a tool schema JSON")
    e = sp.add_parser("execute"); e.add_argument("tool"); e.add_argument("--args", default="{}")
    e.add_argument("--root", default="."); e.add_argument("--svg")
    v = sp.add_parser("verify"); v.add_argument("tool"); v.add_argument("--args", default="{}")
    v.add_argument("--runs", type=int, default=3); v.add_argument("--root", default=".")
    sp.add_parser("info")
    a = p.parse_args(argv)
    if a.cmd in (None, "info"):
        print("==================================================================", flush=True)
        print("  PHANTOM GRID :: DETERMINISTIC TOOL CORE (pg-agent)", flush=True)
        print("  零幻覺自主智能體確定性工具調用內核 (18th Sovereign Weapon)", flush=True)
        print("==================================================================", flush=True)
        if a.cmd is None and argv is None and sys.stdin.isatty():
            _agent_interactive()
    elif a.cmd == "register":
        if a.schema_file:
            try:
                check_schema(json.loads(Path(a.schema_file).read_text(encoding="utf-8")))
                print("[REGISTER] schema OK", flush=True)
            except (ValueError, json.JSONDecodeError) as ex:
                print("[REGISTER] schema INVALID:", ex, flush=True); raise SystemExit(2)
        else:
            print("[REGISTER] builtin tools:", ", ".join(builtin_core().tools), flush=True)
    else:
        core = builtin_core(a.root)
        try:
            args = json.loads(a.args)
            if a.cmd == "execute":
                print("[EXECUTE] OK ->", json.dumps(core.execute(a.tool, args), ensure_ascii=False), flush=True)
                if a.svg:
                    print("[SVG]", generate_svg(core, a.svg), flush=True)
            else:
                print("[VERIFY]", "DETERMINISTIC" if core.verify_determinism(a.tool, args, a.runs) else "NON-DETERMINISTIC", flush=True)
        except ToolRejected as ex:
            print("[REJECTED]", ex, flush=True); raise SystemExit(2)
        except json.JSONDecodeError:
            print("[REJECTED] BAD_JSON_ARGS", flush=True); raise SystemExit(2)


if __name__ == "__main__":
    cli_main()
