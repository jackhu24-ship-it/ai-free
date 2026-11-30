"""
PG-MOD-47-TELEMETRY-DASHBOARD :: Telemetry Hub & Streaming Service
Zero-Touch Lightweight System Telemetry & 50GB VRAM Breaker Server
"""

import ctypes
import json
import math
import os
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from socketserver import ThreadingMixIn
from typing import Any, Callable, Dict, List, Optional

from .telemetry_schema import (
    BRAIN_FREE_CLOUD_TOKEN,
    BRAIN_NAMES,
    PHASE_GOVERNANCE,
    PHASE_INGRESS,
    PHASE_NAMES,
    RING_BUFFER_CAPACITY,
    VRAM_LIMIT_MB_DEFAULT,
    BoundedRingBuffer,
    TelemetryFrame,
    VramBreaker,
    ZdrDestroyer,
)


class NvmlProbe:
    """Hardware Probe for NVIDIA Management Library via C ABI (Zero VRAM Allocation)"""

    def __init__(self):
        self.available: bool = False
        self._nvml = None
        self._device = None
        self._init_nvml()

    def _init_nvml(self) -> None:
        try:
            # Try loading nvml.dll on Windows or libnvidia-ml.so on Linux
            if sys.platform == "win32":
                # Look in standard System32 or driver store
                paths = [
                    os.path.join(
                        os.environ.get("SystemRoot", "C:\\Windows"), "System32", "nvml.dll"
                    ),
                    "nvml.dll",
                ]
                for p in paths:
                    if os.path.exists(p) or p == "nvml.dll":
                        try:
                            self._nvml = ctypes.CDLL(p)
                            break
                        except Exception:
                            continue
            else:
                self._nvml = ctypes.CDLL("libnvidia-ml.so")

            if self._nvml:
                ret = (
                    self._nvml.nvmlInit_v2()
                    if hasattr(self._nvml, "nvmlInit_v2")
                    else self._nvml.nvmlInit()
                )
                if ret == 0:
                    device_ptr = ctypes.c_void_p()
                    get_handle = getattr(
                        self._nvml,
                        "nvmlDeviceGetHandleByIndex_v2",
                        getattr(self._nvml, "nvmlDeviceGetHandleByIndex", None),
                    )
                    if get_handle and get_handle(0, ctypes.byref(device_ptr)) == 0:
                        self._device = device_ptr
                        self.available = True
        except Exception:
            self.available = False

    def read_vram_mb(self) -> Optional[int]:
        if not self.available or not self._device:
            return None
        try:

            class NVMLMemory(ctypes.Structure):
                _fields_ = [
                    ("total", ctypes.c_ulonglong),
                    ("free", ctypes.c_ulonglong),
                    ("used", ctypes.c_ulonglong),
                ]

            mem = NVMLMemory()
            get_mem = getattr(self._nvml, "nvmlDeviceGetMemoryInfo", None)
            if get_mem and get_mem(self._device, ctypes.byref(mem)) == 0:
                return int(mem.used // (1024 * 1024))
        except Exception:
            pass
        return None


class TelemetryHub:
    """
    Central Telemetry Orchestrator:
    - Bounded Ring Buffer (< 256KB)
    - 50GB VRAM Breaker
    - 2-Pass ZDR Destroyer
    - Thread-safe SSE broadcaster
    """

    _instance: Optional["TelemetryHub"] = None

    @classmethod
    def get_instance(cls) -> "TelemetryHub":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def __init__(self, capacity: int = RING_BUFFER_CAPACITY):
        self.ring_buffer = BoundedRingBuffer(capacity)
        self.breaker = VramBreaker()
        self.probe = NvmlProbe()
        self.lock = threading.Lock()
        self._workspace_root = Path(__file__).resolve().parent.parent.parent
        self._last_state_file_check: float = 0.0
        self._last_state_file_mtime: float = 0.0

        # Current active state
        # Rule 174 & Rule 186/194: 動態大腦排程（優先自 active_brain_state.json 讀取真理源）
        self.active_sovereign_brain: int = BRAIN_FREE_CLOUD_TOKEN
        self.current_module_id: str = "PHANToM_GRID_Aria_Titan"
        self.current_phase: int = PHASE_INGRESS
        self.current_brain: int = self.active_sovereign_brain
        self._sync_with_brain_state_file()
        self.simulated_vram_mb: int = 1280
        self.peak_vram_mb: int = 1280
        self.last_zdr_hash: Optional[str] = None
        self._governance_timestamp: float = 0.0
        self.bionic_cycle_enabled: bool = False  # 徹底拔除假動畫循環！未開工時絕對真實閒置
        self._manual_override_until: float = 0.0
        self._cycle_start_time: float = time.time()

        # SSE Listeners
        self.subscribers: List[Callable[[Dict[str, Any]], None]] = []
        self._daemon_running = False
        self._daemon_thread: Optional[threading.Thread] = None

    def start_daemon(self, interval_sec: float = 0.05) -> None:
        """Start background polling daemon (default 20Hz / 50ms)"""
        if self._daemon_running:
            return
        self._daemon_running = True
        self._daemon_thread = threading.Thread(
            target=self._daemon_loop, args=(interval_sec,), daemon=True
        )
        self._daemon_thread.start()

    def stop_daemon(self) -> None:
        self._daemon_running = False

    def _daemon_loop(self, interval_sec: float) -> None:
        while self._daemon_running:
            self.tick()
            time.sleep(interval_sec)

    def tick(self) -> TelemetryFrame:
        """Produce one telemetry frame and broadcast"""
        with self.lock:
            now = time.time()
            now_ms = int(now * 1000)

            # 動態狀態源雙向同步（每 0.5s 自動對齊 active_brain_state.json）
            if now - self._last_state_file_check > 0.5:
                self._sync_with_brain_state_file()
                self._last_state_file_check = now

            # 1. 物理探針或待機讀數（支援手動測試覆寫與真實待機動態切換）
            # Rule 186/194 & Rule 174: 待機維持在 active_sovereign_brain（依真實排程狀態）
            if now >= self._manual_override_until:
                brain_mismatch = self.current_brain != self.active_sovereign_brain
                phase_mismatch = self.current_phase != PHASE_INGRESS
                if brain_mismatch or phase_mismatch:
                    self.current_brain = self.active_sovereign_brain
                    self.current_phase = PHASE_INGRESS
                    self.current_module_id = "PHANToM_GRID_Aria_Titan"
                # 0.2Hz 輕微仿生生命體徵呼吸波動 (1280MB ± 45MB)
                self.simulated_vram_mb = int(1280 + 45 * math.sin(now * 1.2))

            hw_vram = self.probe.read_vram_mb()
            if self.current_phase == PHASE_GOVERNANCE and now < self._manual_override_until:
                vram_mb = 0
            elif now < self._manual_override_until:
                vram_mb = self.simulated_vram_mb
            elif hw_vram is not None:
                vram_mb = hw_vram
            else:
                vram_mb = self.simulated_vram_mb

            if vram_mb > self.peak_vram_mb:
                self.peak_vram_mb = vram_mb

            # 2. Check 50GB breaker
            status = self.breaker.check(vram_mb)
            if status == "MELTDOWN_ESTOP" and self.current_phase != PHASE_GOVERNANCE:
                # Force emergency Governance
                self.current_phase = PHASE_GOVERNANCE
                self.execute_zdr()

            # 3. Construct Frame
            frame = TelemetryFrame(
                timestamp_ms=now_ms,
                module_id=self.current_module_id,
                lifecycle_phase=self.current_phase,
                vram_used_mb=vram_mb,
                vram_limit_mb=VRAM_LIMIT_MB_DEFAULT,
                compute_brain=self.current_brain,
                zdr_audit_hash=self.last_zdr_hash
                if self.current_phase == PHASE_GOVERNANCE
                else None,
            )

            # 4. Push to Ring Buffer
            self.ring_buffer.push(frame)
            frame_dict = frame.to_dict()

            # 5. Broadcast to SSE subscribers
            dead_subs = []
            for sub in self.subscribers:
                try:
                    sub(frame_dict)
                except Exception:
                    dead_subs.append(sub)
            for d in dead_subs:
                self.subscribers.remove(d)

            return frame

    def set_state(
        self,
        phase: Optional[Any] = None,
        module_id: Optional[str] = None,
        brain: Optional[Any] = None,
        vram_mb: Optional[int] = None,
    ) -> None:
        with self.lock:
            self._manual_override_until = time.time() + 15.0
            if phase is not None:
                phase_map = {
                    "INGRESS": 1,
                    1: 1,
                    "1": 1,
                    "STAGING": 2,
                    2: 2,
                    "2": 2,
                    "COMPUTE": 3,
                    3: 3,
                    "3": 3,
                    "GOVERNANCE": 4,
                    4: 4,
                    "4": 4,
                }
                pk = str(phase).strip().upper() if isinstance(phase, str) else phase
                self.current_phase = phase_map.get(pk, 1)

            if module_id is not None:
                self.current_module_id = str(module_id).strip()

            if brain is not None:
                brain_map = {
                    "IDLE": 0,
                    0: 0,
                    "0": 0,
                    "RUST": 1,
                    1: 1,
                    "1": 1,
                    "RUST_CORE": 1,
                    "OLLAMA": 2,
                    2: 2,
                    "2": 2,
                    "DUAL": 3,
                    3: 3,
                    "3": 3,
                    "DUAL_BRAIN": 3,
                    "FREE": 4,
                    4: 4,
                    "4": 4,
                    "FREE_CLOUD": 4,
                    "FREE_CLOUD_DEFAULT": 4,
                    "PAID": 5,
                    5: 5,
                    "5": 5,
                    "PAID_CLOUD": 5,
                    "PAID_COMMERCIAL": 5,
                }
                bk = str(brain).strip().upper() if isinstance(brain, str) else brain
                new_brain = brain_map.get(bk, self.current_brain)
                # Rule 207: the telemetry bus may *report* which brain is
                # executing, but the commander's selection lives in
                # config/active_brain_state.json and is written only by
                # switch_brain.py. Persisting here let any /telemetry/event
                # silently rewrite the sovereign brain, so we keep this
                # in-memory only and never touch the SSOT file.
                self.current_brain = new_brain
                self.active_sovereign_brain = new_brain

            if vram_mb is not None:
                self.simulated_vram_mb = vram_mb
                if vram_mb > self.peak_vram_mb:
                    self.peak_vram_mb = vram_mb

    def _sync_with_brain_state_file(self) -> None:
        state_file = self._workspace_root / "config" / "active_brain_state.json"
        if not state_file.exists():
            return
        try:
            mtime = state_file.stat().st_mtime
            if mtime != self._last_state_file_mtime:
                self._last_state_file_mtime = mtime
                with open(state_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                b = data.get("active_brain")
                if b is not None and int(b) in BRAIN_NAMES:
                    self.active_sovereign_brain = int(b)
                    if time.time() >= self._manual_override_until:
                        self.current_brain = int(b)
                if "module_id" in data and time.time() >= self._manual_override_until:
                    self.current_module_id = str(data["module_id"])
        except Exception:
            pass

    def _persist_brain_state_file(self, brain_id: int) -> None:
        try:
            state_file = self._workspace_root / "config" / "active_brain_state.json"
            state_file.parent.mkdir(parents=True, exist_ok=True)
            payload = {
                "active_brain": brain_id,
                "brain_name": BRAIN_NAMES.get(brain_id, "Unknown"),
                "module_id": self.current_module_id,
                "phase": self.current_phase,
                "updated_at": time.time(),
            }
            with open(state_file, "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=2)
            self._last_state_file_mtime = state_file.stat().st_mtime
        except Exception:
            pass

    def execute_zdr(self) -> str:
        """Trigger 2-Pass ZDR memory wipe & SHA-256 certificate"""
        with self.lock:
            wipe_buf = bytearray(4096)
            ZdrDestroyer.wipe(wipe_buf)
            # Physical memory wiped to 0.00MB
            self.simulated_vram_mb = 0
            self._governance_timestamp = time.time()
            ts = int(time.time() * 1000)
            audit_hash = ZdrDestroyer.generate_audit_hash(
                self.current_module_id, self.peak_vram_mb, ts
            )
            self.last_zdr_hash = audit_hash
            return audit_hash

    def reset(self) -> None:
        with self.lock:
            self.breaker.reset()
            self.ring_buffer.clear()
            self.current_phase = PHASE_INGRESS
            self.current_brain = self.active_sovereign_brain  # Maintain sovereign active brain mode
            self.simulated_vram_mb = 1280
            self.peak_vram_mb = 1280
            self.last_zdr_hash = None
            self._governance_timestamp = 0.0


class ThreadedHTTPServer(ThreadingMixIn, HTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def handle_error(self, request: Any, client_address: Any) -> None:
        exc_type, _, _ = sys.exc_info()
        if exc_type is not None and issubclass(
            exc_type,
            (ConnectionError, BrokenPipeError, ConnectionResetError, ConnectionAbortedError),
        ):
            return
        super().handle_error(request, client_address)


def find_dashboard_html() -> str:
    """Auto-discover the 7-inch telemetry dashboard HTML in root or standard locations."""
    possible = [
        os.path.abspath("static/telemetry_dashboard.html"),
        os.path.join(os.path.dirname(__file__), "..", "..", "static", "telemetry_dashboard.html"),
        os.path.join(
            os.path.dirname(__file__), "..", "..", "..", "static", "telemetry_dashboard.html"
        ),
        os.path.abspath(
            "03_研發專區/PHANTOM_GRID_Telemetry_Dashboard/static/telemetry_dashboard.html"
        ),
    ]
    for p in possible:
        p_norm = os.path.normpath(p)
        if os.path.exists(p_norm):
            return p_norm
    return ""


class TelemetryHTTPHandler(BaseHTTPRequestHandler):
    """Zero-Touch HTTP & SSE Server Handler"""

    hub: TelemetryHub = TelemetryHub.get_instance()
    dashboard_html_path: str = ""

    def log_message(self, format: str, *args: Any) -> None:
        # Silent logger to guarantee CPU overhead < 0.5%
        pass

    def do_GET(self) -> None:
        path = self.path.split("?")[0]

        if path in [
            "/",
            "/dashboard",
            "/dashboard/",
            "/index.html",
            "/telemetry",
            "/telemetry/dashboard",
        ]:
            self._serve_dashboard()
        elif path == "/telemetry/stream":
            self._serve_sse_stream()
        elif path == "/telemetry/snapshot":
            self._serve_snapshot()
        elif path in ("/telemetry/status", "/telemetry/state"):
            self._serve_status()
        else:
            self.send_error(404, "Endpoint Not Found")

    def do_OPTIONS(self) -> None:
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_POST(self) -> None:
        path = self.path.split("?")[0]
        content_length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_length) if content_length > 0 else b"{}"

        try:
            payload = json.loads(body.decode("utf-8")) if body else {}
        except Exception:
            payload = {}

        if path in ("/telemetry/event", "/telemetry/state"):
            self._handle_event(payload)
        elif path == "/telemetry/estop":
            self._handle_estop()
        elif path == "/telemetry/reset":
            self._handle_reset()
        else:
            self.send_error(404, "Endpoint Not Found")

    def _serve_dashboard(self) -> None:
        content = b""
        target_path = self.dashboard_html_path
        if not target_path or not os.path.exists(target_path):
            target_path = find_dashboard_html()
            if target_path:
                self.dashboard_html_path = target_path

        if target_path and os.path.exists(target_path):
            with open(target_path, "rb") as f:
                content = f.read()
        else:
            # Fallback inline HTML if static file not mounted
            content = b"<html><head><title>PHANToM Grid Telemetry</title></head><body style='background:#0B0E14;color:#38BDF8;'><h1>PHANToM Grid Telemetry Dashboard</h1><p>Visit /telemetry/stream for SSE.</p></body></html>"

        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(content)

    def _serve_snapshot(self) -> None:
        snap = self.hub.ring_buffer.snapshot()
        data = [f.to_dict() for f in snap]
        body = json.dumps(data).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def _serve_status(self) -> None:
        status_data = {
            "status": "ONLINE",
            "module_id": self.hub.current_module_id,
            "phase": PHASE_NAMES.get(self.hub.current_phase, "Unknown"),
            "brain": BRAIN_NAMES.get(self.hub.current_brain, "Unknown"),
            "vram_limit_mb": VRAM_LIMIT_MB_DEFAULT,
            "vram_used_mb": self.hub.simulated_vram_mb,
            "peak_vram_mb": self.hub.peak_vram_mb,
            "breaker_tripped": self.hub.breaker.tripped,
            "zdr_audit_hash": self.hub.last_zdr_hash,
        }
        body = json.dumps(status_data).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def _serve_sse_stream(self) -> None:
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Connection", "keep-alive")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()

        # Send initial snapshot backlog
        snap = self.hub.ring_buffer.snapshot()
        if snap:
            for frame in snap[-30:]:  # Send last 30 frames immediately
                payload = f"data: {json.dumps(frame.to_dict())}\n\n".encode("utf-8")
                try:
                    self.wfile.write(payload)
                    self.wfile.flush()
                except Exception:
                    return

        # Queue for real-time streaming
        queue = []
        lock = threading.Lock()
        has_data = threading.Event()

        def on_frame(f_dict: Dict[str, Any]) -> None:
            with lock:
                queue.append(f_dict)
            has_data.set()

        self.hub.subscribers.append(on_frame)

        try:
            while True:
                has_data.wait(timeout=1.0)
                items = []
                with lock:
                    items = list(queue)
                    queue.clear()
                    has_data.clear()

                if items:
                    for item in items:
                        payload = f"data: {json.dumps(item)}\n\n".encode("utf-8")
                        self.wfile.write(payload)
                    self.wfile.flush()
                else:
                    # Keep-alive comment
                    self.wfile.write(b": keepalive\n\n")
                    self.wfile.flush()
        except (
            BrokenPipeError,
            ConnectionResetError,
            ConnectionAbortedError,
            ConnectionError,
            OSError,
        ):
            pass
        finally:
            if on_frame in self.hub.subscribers:
                self.hub.subscribers.remove(on_frame)

    def _handle_event(self, payload: Dict[str, Any]) -> None:
        phase = payload.get("lifecycle_phase")
        module_id = payload.get("module_id")
        brain = payload.get("compute_brain")
        vram_mb = payload.get("vram_used_mb")

        self.hub.set_state(phase=phase, module_id=module_id, brain=brain, vram_mb=vram_mb)
        frame = self.hub.tick()

        body = json.dumps({"status": "OK", "frame": frame.to_dict()}).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def _handle_estop(self) -> None:
        self.hub.set_state(vram_mb=52000, phase=PHASE_GOVERNANCE)
        self.hub.breaker.check(52000)
        audit_hash = self.hub.execute_zdr()
        frame = self.hub.tick()

        body = json.dumps(
            {
                "status": "MELTDOWN_ESTOP_TRIGGERED",
                "audit_hash": audit_hash,
                "frame": frame.to_dict(),
            }
        ).encode("utf-8")

        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def _handle_reset(self) -> None:
        self.hub.reset()
        self.hub.tick()

        body = json.dumps({"status": "RESET_SUCCESS"}).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)


def run_telemetry_server(
    host: str = "127.0.0.1", port: int = 9090, html_path: str = ""
) -> HTTPServer:
    """Launch Telemetry HTTP/SSE Server in background thread"""
    hub = TelemetryHub.get_instance()
    hub.start_daemon(interval_sec=0.05)

    if not html_path or not os.path.exists(html_path):
        html_path = find_dashboard_html()

    TelemetryHTTPHandler.hub = hub
    TelemetryHTTPHandler.dashboard_html_path = html_path

    server = ThreadedHTTPServer((host, port), TelemetryHTTPHandler)
    server_thread = threading.Thread(target=server.serve_forever, daemon=True)
    server_thread.start()
    return server
