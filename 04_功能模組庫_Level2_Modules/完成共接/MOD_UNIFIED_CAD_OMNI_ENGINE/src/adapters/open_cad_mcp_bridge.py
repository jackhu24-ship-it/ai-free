# -*- coding: utf-8 -*-
"""
PHANToM Grid :: MOD_UNIFIED_CAD_OMNI_ENGINE
Track A adapter -- Open CAD Studio MCP JSON-RPC 2.0 bridge (DWG/DXF).

Scope, stated honestly:
- DXF read/write is REAL through ezdxf. Without ezdxf the writer refuses
  instead of emitting a hand-rolled pseudo-DXF that AutoCAD would reject.
- DWG is a closed binary format. This bridge never fabricates one. It can
  copy an existing DWG or drive an external converter (LibreDWG / ODA).
- stdio transport uses a reader thread plus a stderr drain thread, so a
  verbose server cannot dead-lock the pipe.
- Workspace containment uses realpath + commonpath (junction safe).
"""
from __future__ import annotations

import hashlib
import http.client
import json
import os
import queue
import shutil
import subprocess
import sys
import threading
import time
import urllib.parse
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

_SRC = Path(__file__).resolve().parent.parent
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from zdr_audit import guard_finite  # noqa: E402

ALLOWED_CAD_EXTENSIONS = {".dwg", ".dxf"}


class CadBridgeError(RuntimeError):
    """Base error for Open CAD Studio MCP bridge operations."""


class CadPathBoundaryError(PermissionError):
    """Raised when a path escapes the allowed workspace sandbox."""


class CadJsonRpcError(CadBridgeError):
    def __init__(self, code: int, message: str, data: Any = None) -> None:
        super().__init__(f"JSON-RPC Error [{code}]: {message}")
        self.code = code
        self.message = message
        self.data = data


class CadFormatError(CadBridgeError):
    """Raised when a format cannot be produced truthfully by this environment."""


@dataclass
class CadFileArtifact:
    path: str
    format: str
    exists: bool
    size_bytes: int
    header_signature: str
    sha256: str
    extra_meta: Dict[str, Any] = field(default_factory=dict)

    def as_dict(self) -> Dict[str, Any]:
        return {
            "path": self.path,
            "format": self.format,
            "exists": self.exists,
            "size_bytes": self.size_bytes,
            "header_signature": self.header_signature,
            "sha256": self.sha256,
            "extra_meta": self.extra_meta,
        }


class _StdioSession:
    """Non-blocking-ish stdio session with drained stderr and thread reader."""

    def __init__(self, command: List[str]) -> None:
        self.command = command
        self.proc: Optional[subprocess.Popen] = None
        self._lines: "queue.Queue[Optional[str]]" = queue.Queue()
        self._reader: Optional[threading.Thread] = None
        self._err_reader: Optional[threading.Thread] = None
        self.stderr_tail: List[str] = []

    def start(self) -> None:
        if self.proc is not None and self.proc.poll() is None:
            return
        self.proc = subprocess.Popen(
            self.command,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace",
            bufsize=1,
        )
        self._reader = threading.Thread(target=self._pump_stdout, daemon=True)
        self._err_reader = threading.Thread(target=self._pump_stderr, daemon=True)
        self._reader.start()
        self._err_reader.start()

    def _pump_stdout(self) -> None:
        assert self.proc is not None and self.proc.stdout is not None
        for line in self.proc.stdout:
            self._lines.put(line)
        self._lines.put(None)

    def _pump_stderr(self) -> None:
        assert self.proc is not None and self.proc.stderr is not None
        for line in self.proc.stderr:
            self.stderr_tail.append(line.rstrip("\n"))
            if len(self.stderr_tail) > 200:
                del self.stderr_tail[:100]

    def send(self, line: str) -> None:
        self.start()
        assert self.proc is not None and self.proc.stdin is not None
        self.proc.stdin.write(line + "\n")
        self.proc.stdin.flush()

    def read_until(self, predicate, timeout_sec: float) -> Dict[str, Any]:
        deadline = time.monotonic() + timeout_sec
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError("timed out waiting for JSON-RPC response")
            try:
                item = self._lines.get(timeout=remaining)
            except queue.Empty:
                raise TimeoutError("timed out waiting for JSON-RPC response")
            if item is None:
                raise CadBridgeError(
                    "MCP stdio server closed stdout. stderr tail: "
                    + " | ".join(self.stderr_tail[-5:])
                )
            stripped = item.strip()
            if not stripped:
                continue
            try:
                parsed = json.loads(stripped)
            except json.JSONDecodeError:
                continue
            if predicate(parsed):
                return parsed

    def close(self) -> None:
        if self.proc is None:
            return
        try:
            if self.proc.stdin:
                self.proc.stdin.close()
        except Exception:
            pass
        try:
            self.proc.terminate()
            self.proc.wait(timeout=3.0)
        except Exception:
            try:
                self.proc.kill()
            except Exception:
                pass
        self.proc = None


class JsonRpc2Client:
    """Dependency-free JSON-RPC 2.0 client over Stdio or HTTP."""

    def __init__(
        self,
        transport: str = "stdio",
        stdio_command: Optional[List[str]] = None,
        http_url: str = "http://127.0.0.1:3000/mcp",
        timeout_sec: float = 10.0,
    ) -> None:
        self.transport = transport.lower()
        self.stdio_command = stdio_command or []
        self.http_url = http_url
        self.timeout_sec = float(timeout_sec)
        self._session: Optional[_StdioSession] = None
        self._next_id = 1

    def start(self) -> None:
        if self.transport == "stdio":
            if not self.stdio_command:
                raise CadBridgeError("stdio_command is required for transport='stdio'")
            if self._session is None:
                self._session = _StdioSession(self.stdio_command)
            self._session.start()

    def close(self) -> None:
        if self._session is not None:
            self._session.close()
            self._session = None

    def notify(self, method: str, params: Optional[Dict[str, Any]] = None) -> None:
        raw = json.dumps(
            {"jsonrpc": "2.0", "method": method, "params": params or {}},
            ensure_ascii=False,
        )
        if self.transport == "stdio":
            self.start()
            assert self._session is not None
            self._session.send(raw)
        elif self.transport == "http":
            self._post_http(raw)
        else:
            raise CadBridgeError(f"Unsupported transport: {self.transport}")

    def call(self, method: str, params: Optional[Dict[str, Any]] = None) -> Any:
        req_id = self._next_id
        self._next_id += 1
        raw = json.dumps(
            {"jsonrpc": "2.0", "id": req_id, "method": method, "params": params or {}},
            ensure_ascii=False,
        )
        if self.transport == "stdio":
            self.start()
            assert self._session is not None
            self._session.send(raw)
            resp = self._session.read_until(
                lambda obj: isinstance(obj, dict) and obj.get("id") == req_id,
                self.timeout_sec,
            )
        elif self.transport == "http":
            resp = self._post_http(raw)
        else:
            raise CadBridgeError(f"Unsupported transport: {self.transport}")

        if not isinstance(resp, dict):
            raise CadBridgeError("Malformed JSON-RPC response object")
        if resp.get("error"):
            err = resp["error"]
            raise CadJsonRpcError(
                code=int(err.get("code", -32603)),
                message=str(err.get("message", "Unknown RPC error")),
                data=err.get("data"),
            )
        return resp.get("result")

    def _post_http(self, body: str) -> Optional[Dict[str, Any]]:
        parsed = urllib.parse.urlparse(self.http_url)
        host = parsed.hostname or "127.0.0.1"
        port = parsed.port or (443 if parsed.scheme == "https" else 80)
        path = parsed.path or "/mcp"
        if parsed.query:
            path = f"{path}?{parsed.query}"
        conn_cls = http.client.HTTPSConnection if parsed.scheme == "https" else http.client.HTTPConnection
        conn = conn_cls(host, port, timeout=self.timeout_sec)
        try:
            conn.request(
                "POST",
                path,
                body=body.encode("utf-8"),
                headers={"Content-Type": "application/json", "Accept": "application/json"},
            )
            resp = conn.getresponse()
            payload = resp.read()
            if resp.status >= 400:
                raise CadBridgeError(
                    f"HTTP {resp.status}: {payload.decode('utf-8', 'replace')[:300]}"
                )
            if not payload:
                return None
            return json.loads(payload.decode("utf-8"))
        finally:
            conn.close()


class OpenCadStudioMcpBridge:
    """Track A adapter. Native DXF via ezdxf; DWG only via converter/copy."""

    DRAWING_TOOL_ALIASES: Dict[str, List[str]] = {
        "draw_line": ["draw_line", "create_line", "add_line", "line"],
        "draw_circle": ["draw_circle", "create_circle", "add_circle", "circle"],
        "draw_arc": ["draw_arc", "create_arc", "add_arc", "arc"],
        "draw_polyline": ["draw_polyline", "create_polyline", "add_polyline", "polyline"],
        "set_layer": ["set_layer", "create_layer", "manage_layer"],
        "extrude_3d": ["extrude_3d", "extrude", "extrude_face"],
        "revolve_3d": ["revolve_3d", "revolve"],
        "boolean_op": ["boolean_op", "boolean", "csg_boolean"],
    }

    SAVE_TOOL_ALIASES = ["save_drawing", "save_file", "export_file", "save_as", "write_cad"]

    def __init__(
        self,
        workspace_root: str | Path,
        transport: str = "stdio",
        stdio_command: Optional[List[str]] = None,
        http_url: str = "http://127.0.0.1:3000/mcp",
        timeout_sec: float = 10.0,
        vault=None,
    ) -> None:
        self.workspace_root = Path(workspace_root).resolve()
        self.workspace_root.mkdir(parents=True, exist_ok=True)
        self.rpc = JsonRpc2Client(transport, stdio_command, http_url, timeout_sec)
        self.transport = transport
        self._initialized = False
        self._available_tools: Dict[str, Dict[str, Any]] = {}
        self._scratchpad = bytearray(4096)
        self._staged_entities: List[Dict[str, Any]] = []
        self._vault = vault
        if vault is not None:
            vault.register(self._scratchpad)

    # -- capability ------------------------------------------------------
    @staticmethod
    def probe() -> Dict[str, Any]:
        try:
            import ezdxf  # type: ignore

            dxf = {"available": True, "version": getattr(ezdxf, "__version__", "unknown")}
        except Exception as exc:
            dxf = {"available": False, "reason": f"{type(exc).__name__}: {exc}"}
        converters = [name for name in ("dwg2dxf", "dxf2dwg", "ODAFileConverter") if shutil.which(name)]
        return {
            "track": "A",
            "engine": "OpenCADStudioMCP",
            "dxf_native": dxf,
            "dwg_converter": converters,
            "dwg_native_python": False,
            "verdict": "REAL" if dxf["available"] else "UNAVAILABLE",
        }

    # -- MCP handshake ---------------------------------------------------
    def initialize_mcp(self) -> Dict[str, Any]:
        init_result = self.rpc.call(
            "initialize",
            {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {"listChanged": False}},
                "clientInfo": {"name": "phantom-grid-omni-cad-bridge", "version": "1.1.0"},
            },
        )
        self.rpc.notify("notifications/initialized", {})
        self._initialized = True
        self._available_tools = {}
        cursor: Optional[str] = None
        pages = 0
        while True:
            params: Dict[str, Any] = {}
            if cursor:
                params["cursor"] = cursor
            page = self.rpc.call("tools/list", params) or {}
            for tool in page.get("tools", []):
                if isinstance(tool, dict) and "name" in tool:
                    self._available_tools[tool["name"]] = tool
            cursor = page.get("nextCursor")
            pages += 1
            if not cursor or pages >= 50:
                break
        return {
            "serverInfo": init_result.get("serverInfo") if isinstance(init_result, dict) else init_result,
            "tools": sorted(self._available_tools),
            "pages": pages,
        }

    def list_tools(self) -> List[str]:
        if not self._initialized:
            self.initialize_mcp()
        return sorted(self._available_tools)

    def call_mcp_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Any:
        if not self._initialized:
            self.initialize_mcp()
        return self.rpc.call("tools/call", {"name": tool_name, "arguments": arguments})

    def _find_matching_tool(self, candidates: List[str]) -> Optional[str]:
        for name in candidates:
            if name in self._available_tools:
                return name
        for available in self._available_tools:
            low = available.lower()
            if any(c.lower() in low for c in candidates):
                return available
        return None

    # -- mapped drawing tools (staged locally, dispatched if server has them)
    @staticmethod
    def _finite(values: List[float], label: str) -> None:
        guard_finite(values, label)

    def _dispatch(self, op: str, entity: Dict[str, Any]) -> Dict[str, Any]:
        self._staged_entities.append(entity)
        mapped = None
        response = None
        try:
            if not self._initialized:
                self.initialize_mcp()
            mapped = self._find_matching_tool(self.DRAWING_TOOL_ALIASES.get(op, [op]))
            if mapped:
                response = self.call_mcp_tool(mapped, entity)
        except Exception as exc:
            response = {"staged_only": True, "reason": f"{type(exc).__name__}: {exc}"}
        return {
            "op": op,
            "mapped_mcp_tool": mapped,
            "staged_count": len(self._staged_entities),
            "mcp_response": response,
        }

    def draw_line(self, start: List[float], end: List[float], layer: str = "0") -> Dict[str, Any]:
        self._finite(list(start) + list(end), "line_coords")
        return self._dispatch(
            "draw_line",
            {"type": "LINE", "start": [float(v) for v in start], "end": [float(v) for v in end], "layer": layer},
        )

    def draw_circle(self, center: List[float], radius: float, layer: str = "0") -> Dict[str, Any]:
        self._finite(list(center) + [radius], "circle_params")
        if radius <= 0:
            raise ValueError("radius must be positive")
        return self._dispatch(
            "draw_circle",
            {"type": "CIRCLE", "center": [float(v) for v in center], "radius": float(radius), "layer": layer},
        )

    def draw_arc(
        self, center: List[float], radius: float, start_angle: float, end_angle: float, layer: str = "0"
    ) -> Dict[str, Any]:
        self._finite(list(center) + [radius, start_angle, end_angle], "arc_params")
        if radius <= 0:
            raise ValueError("radius must be positive")
        return self._dispatch(
            "draw_arc",
            {
                "type": "ARC",
                "center": [float(v) for v in center],
                "radius": float(radius),
                "start_angle": float(start_angle),
                "end_angle": float(end_angle),
                "layer": layer,
            },
        )

    def draw_polyline(self, points: List[List[float]], closed: bool = False, layer: str = "0") -> Dict[str, Any]:
        if len(points) < 2:
            raise ValueError("polyline requires at least 2 points")
        self._finite([c for p in points for c in p], "polyline_points")
        return self._dispatch(
            "draw_polyline",
            {"type": "LWPOLYLINE", "points": [[float(c) for c in p] for p in points], "closed": bool(closed), "layer": layer},
        )

    def set_layer(self, layer_name: str, color_aci: int = 7, linetype: str = "Continuous") -> Dict[str, Any]:
        if not layer_name.strip():
            raise ValueError("layer_name must not be empty")
        if not 1 <= color_aci <= 255:
            raise ValueError("color_aci must be in 1..255")
        payload = {"layer_name": layer_name, "color_aci": int(color_aci), "linetype": linetype}
        self._staged_layers = getattr(self, "_staged_layers", [])
        self._staged_layers.append(payload)
        return self._dispatch("set_layer", payload)

    def extrude_3d(self, profile_id: str, height: float, taper_angle_deg: float = 0.0) -> Dict[str, Any]:
        self._finite([height, taper_angle_deg], "extrude_3d")
        if height <= 0:
            raise ValueError("height must be positive")
        damped = abs(taper_angle_deg) > 45.0
        eff = round(height / 1.35, 6) if damped else float(height)
        return self._dispatch(
            "extrude_3d",
            {"profile_id": profile_id, "height": eff, "taper_angle_deg": float(taper_angle_deg), "damping_applied": damped},
        )

    def revolve_3d(self, profile_id: str, angle_deg: float = 360.0, axis: str = "Z") -> Dict[str, Any]:
        self._finite([angle_deg], "revolve_3d")
        return self._dispatch(
            "revolve_3d", {"profile_id": profile_id, "angle_deg": float(angle_deg), "axis": axis.upper()}
        )

    def boolean_op(self, operation: str, target_id: str, tool_id: str) -> Dict[str, Any]:
        op = operation.lower()
        if op not in {"union", "subtract", "intersect"}:
            raise ValueError(f"unsupported boolean operation: {operation}")
        return self._dispatch("boolean_op", {"operation": op, "target_id": target_id, "tool_id": tool_id})

    # -- sandbox ---------------------------------------------------------
    def _resolve_safe_path(self, raw: str | Path, enforce_cad_ext: bool = True) -> Path:
        candidate = Path(raw)
        resolved = candidate.resolve() if candidate.is_absolute() else (self.workspace_root / candidate).resolve()
        root = os.path.normcase(str(self.workspace_root))
        target = os.path.normcase(str(resolved))
        try:
            common = os.path.commonpath([root, target])
        except ValueError as exc:
            raise CadPathBoundaryError(f"path comparison failed: {exc}") from exc
        if common != root:
            raise CadPathBoundaryError(
                f"'{resolved}' escapes workspace '{self.workspace_root}'"
            )
        if enforce_cad_ext and resolved.suffix.lower() not in ALLOWED_CAD_EXTENSIONS:
            raise ValueError(
                f"unsupported extension '{resolved.suffix}', expected {sorted(ALLOWED_CAD_EXTENSIONS)}"
            )
        return resolved

    # -- read ------------------------------------------------------------
    @staticmethod
    def _detect_format(path: Path) -> str:
        ext = path.suffix.lower()
        if ext == ".dwg":
            return "DWG"
        if ext == ".dxf":
            return "DXF"
        raise ValueError(f"unsupported extension: {ext}")

    @staticmethod
    def _inspect_dwg_header(raw: bytes) -> Dict[str, Any]:
        sig = raw[:6].decode("ascii", errors="replace")
        era = {
            "AC1015": "AutoCAD 2000",
            "AC1018": "AutoCAD 2004",
            "AC1021": "AutoCAD 2007",
            "AC1024": "AutoCAD 2010",
            "AC1027": "AutoCAD 2013",
            "AC1032": "AutoCAD 2018+",
        }.get(sig, "unknown")
        return {"dwg_code": sig, "autocad_era": era, "header_valid": sig.startswith("AC10")}

    def read_cad_file(self, file_path: str | Path, via_mcp_if_available: bool = False) -> Dict[str, Any]:
        target = self._resolve_safe_path(file_path)
        fmt = self._detect_format(target)
        if not target.is_file():
            raise FileNotFoundError(f"CAD file not found: {target}")

        mcp_response = None
        if via_mcp_if_available:
            try:
                self.initialize_mcp()
                tool = self._find_matching_tool(["open_file", "read_cad", "load_drawing", "inspect_file"])
                if tool:
                    mcp_response = self.call_mcp_tool(tool, {"path": str(target), "file_path": str(target)})
            except Exception as exc:
                mcp_response = {"fallback": True, "reason": f"{type(exc).__name__}: {exc}"}

        raw = target.read_bytes()
        extra: Dict[str, Any] = {}
        if fmt == "DWG":
            extra = self._inspect_dwg_header(raw)
        else:
            try:
                import ezdxf  # type: ignore

                doc = ezdxf.readfile(str(target))
                msp = doc.modelspace()
                extra = {
                    "dxf_version": doc.dxfversion,
                    "layers": [layer.dxf.name for layer in doc.layers],
                    "modelspace_entities": len(msp),
                }
            except Exception as exc:
                lines = raw.decode("utf-8", errors="ignore").splitlines()
                extra = {
                    "ezdxf_error": f"{type(exc).__name__}: {exc}",
                    "line_count": len(lines),
                    "has_eof": lines[-1].strip() == "EOF" if lines else False,
                }

        artifact = CadFileArtifact(
            path=str(target),
            format=fmt,
            exists=True,
            size_bytes=len(raw),
            header_signature=raw[:16].hex(),
            sha256=hashlib.sha256(raw).hexdigest(),
            extra_meta=extra,
        )
        return {"artifact": artifact.as_dict(), "mcp_response": mcp_response}

    # -- DXF write -------------------------------------------------------
    def write_dxf_drawing(
        self,
        out_path: str | Path,
        entities: Optional[List[Dict[str, Any]]] = None,
        layer_name: str = "0",
    ) -> CadFileArtifact:
        try:
            import ezdxf  # type: ignore
        except ImportError as exc:
            raise CadFormatError(
                "ezdxf is required to emit a spec-compliant DXF; refusing to fabricate one"
            ) from exc

        target = self._resolve_safe_path(out_path)
        if self._detect_format(target) != "DXF":
            raise ValueError("write_dxf_drawing requires a .dxf target")
        ents = list(entities) if entities is not None else list(self._staged_entities)
        ents = [e for e in ents if str(e.get("type", "")).upper() in {"LINE", "CIRCLE", "ARC", "POINT", "LWPOLYLINE"}]
        if not ents:
            raise ValueError("no drawable entities; stage LINE/CIRCLE/ARC/POINT/LWPOLYLINE first")
        target.parent.mkdir(parents=True, exist_ok=True)

        doc = ezdxf.new(dxfversion="R2010", setup=True)
        if layer_name not in doc.layers:
            doc.layers.add(name=layer_name)
        msp = doc.modelspace()
        written = 0
        for ent in ents:
            etype = str(ent.get("type", "LINE")).upper()
            layer = str(ent.get("layer", layer_name))
            if etype == "LINE":
                s = ent["start"]
                e = ent["end"]
                msp.add_line((float(s[0]), float(s[1])), (float(e[0]), float(e[1])), dxfattribs={"layer": layer})
            elif etype == "CIRCLE":
                c = ent["center"]
                msp.add_circle((float(c[0]), float(c[1])), radius=float(ent["radius"]), dxfattribs={"layer": layer})
            elif etype == "ARC":
                c = ent["center"]
                msp.add_arc(
                    (float(c[0]), float(c[1])),
                    radius=float(ent["radius"]),
                    start_angle=float(ent.get("start_angle", 0.0)),
                    end_angle=float(ent.get("end_angle", 90.0)),
                    dxfattribs={"layer": layer},
                )
            elif etype == "POINT":
                p = ent["point"]
                msp.add_point((float(p[0]), float(p[1])), dxfattribs={"layer": layer})
            elif etype == "LWPOLYLINE":
                pts = [(float(p[0]), float(p[1])) for p in ent["points"]]
                msp.add_lwpolyline(pts, close=bool(ent.get("closed", False)), dxfattribs={"layer": layer})
            else:
                raise ValueError(f"unsupported entity type: {etype}")
            written += 1

        doc.saveas(str(target))

        # Round-trip verification: the file must reopen and expose the entities.
        check = ezdxf.readfile(str(target))
        reopened = len(check.modelspace())
        if reopened != written:
            raise CadBridgeError(f"round-trip mismatch: wrote {written}, reopened {reopened}")

        raw = target.read_bytes()
        return CadFileArtifact(
            path=str(target),
            format="DXF",
            exists=True,
            size_bytes=len(raw),
            header_signature=raw[:16].hex(),
            sha256=hashlib.sha256(raw).hexdigest(),
            extra_meta={
                "entities_written": written,
                "entities_reopened": reopened,
                "layer": layer_name,
                "dxf_version": check.dxfversion,
            },
        )

    # -- DWG write -------------------------------------------------------
    def write_dwg_file(
        self,
        out_path: str | Path,
        source_cad_path: Optional[str | Path] = None,
        dwg_converter_cli: Optional[List[str]] = None,
    ) -> CadFileArtifact:
        target = self._resolve_safe_path(out_path)
        if self._detect_format(target) != "DWG":
            raise ValueError("write_dwg_file requires a .dwg target")
        target.parent.mkdir(parents=True, exist_ok=True)

        if dwg_converter_cli and source_cad_path:
            src = self._resolve_safe_path(source_cad_path)
            if not src.is_file():
                raise FileNotFoundError(f"source CAD file not found: {src}")
            cmd = [part.format(input=str(src), output=str(target)) for part in dwg_converter_cli]
            subprocess.run(cmd, check=True)
        elif source_cad_path:
            src = self._resolve_safe_path(source_cad_path)
            if not src.is_file():
                raise FileNotFoundError(f"source CAD file not found: {src}")
            shutil.copy2(src, target)
        else:
            raise CadFormatError(
                "A native DWG cannot be authored from scratch here. Provide source_cad_path "
                "or dwg_converter_cli (LibreDWG / ODA)."
            )

        raw = target.read_bytes()
        meta = self._inspect_dwg_header(raw)
        if not meta["header_valid"]:
            target.unlink(missing_ok=True)
            raise CadBridgeError("produced file is not a valid DWG (bad AC10xx signature)")
        return CadFileArtifact(
            path=str(target),
            format="DWG",
            exists=True,
            size_bytes=len(raw),
            header_signature=raw[:16].hex(),
            sha256=hashlib.sha256(raw).hexdigest(),
            extra_meta=meta,
        )

    def close(self) -> None:
        self.rpc.close()
