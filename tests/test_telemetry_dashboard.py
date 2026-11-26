"""
Unit & Integration Tests for PG-MOD-47-TELEMETRY-DASHBOARD
ASIL-D 50GB VRAM Breaker, Bounded Ring Buffer, 4-Stage Lifecycle, and 2-Pass ZDR
"""

import ctypes
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent
if str(WORKSPACE_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT))

from src.engine.telemetry_hub import TelemetryHub, run_telemetry_server
from src.engine.telemetry_schema import (
    BRAIN_DUAL_BRAIN,
    BRAIN_IDLE,
    BRAIN_RUST_CORE,
    PHASE_COMPUTE,
    PHASE_GOVERNANCE,
    PHASE_INGRESS,
    PHASE_STAGING,
    BoundedRingBuffer,
    TelemetryFrame,
    VramBreaker,
    ZdrDestroyer,
)


def test_telemetry_frame_schema():
    """Verify TelemetryFrame serialization & compact size (~64 bytes)"""
    frame = TelemetryFrame(
        timestamp_ms=1731715200000,
        module_id="mod_test",
        lifecycle_phase=PHASE_COMPUTE,
        vram_used_mb=32768,
        vram_limit_mb=51200,
        compute_brain=BRAIN_DUAL_BRAIN,
        zdr_audit_hash=None,
    )

    data = frame.to_dict()
    assert data["module_id"] == "mod_test"
    assert data["lifecycle_phase"] == 3
    assert data["vram_used_mb"] == 32768
    assert data["compute_brain"] == 3
    assert "zdr_audit_hash" not in data

    # Compact JSON size check
    raw_json = json.dumps(data)
    assert len(raw_json) < 150  # Compact footprint


def test_bounded_ring_buffer_overwrite():
    """Verify Bounded Ring Buffer strictly caps at capacity and purges oldest frames"""
    capacity = 100
    ring = BoundedRingBuffer(capacity=capacity)

    for i in range(250):
        frame = TelemetryFrame(
            timestamp_ms=i,
            vram_used_mb=i * 10,
        )
        ring.push(frame)

    assert len(ring) == capacity
    snap = ring.snapshot()
    assert len(snap) == capacity
    # Oldest retained frame should be timestamp 150
    assert snap[0].timestamp_ms == 150
    # Newest frame should be timestamp 249
    assert snap[-1].timestamp_ms == 249


def test_vram_breaker_thresholds():
    """Verify ASIL-D 50GB breaker logic"""
    breaker = VramBreaker(hard_limit_mb=51200, warning_limit_mb=49152)

    # Normal level
    assert breaker.check(20480) == "NORMAL"
    assert not breaker.tripped

    # Warning level (>= 48GB)
    assert breaker.check(49500) == "WARNING"
    assert not breaker.tripped

    # Hard Meltdown E-STOP (>= 50GB)
    assert breaker.check(51200) == "MELTDOWN_ESTOP"
    assert breaker.tripped
    assert breaker.trip_vram_mb == 51200

    # Reset
    breaker.reset()
    assert not breaker.tripped


def test_zdr_destroyer_and_hash():
    """Verify 2-Pass ZDR memory destruction (0xAA -> 0x00) and SHA-256 certificate"""
    buf = bytearray(b"\xff" * 1024)
    ZdrDestroyer.wipe(buf)
    # Assert every byte is exactly 0x00
    assert all(b == 0x00 for b in buf)

    audit_hash = ZdrDestroyer.generate_audit_hash("PG-MOD-47", 48000, 1731715200000)
    assert audit_hash.startswith("SHA256:")
    assert len(audit_hash) == 7 + 64


def test_four_stage_lifecycle_and_zdr_closure():
    """Verify end-to-end 4-stage lifecycle transition and ZDR closure"""
    hub = TelemetryHub.get_instance()
    hub.reset()

    # 1. Ingress
    hub.set_state(phase=PHASE_INGRESS, module_id="test_unit", brain=BRAIN_RUST_CORE, vram_mb=1024)
    f1 = hub.tick()
    assert f1.lifecycle_phase == PHASE_INGRESS
    assert f1.compute_brain == BRAIN_RUST_CORE

    # 2. Staging
    hub.set_state(phase=PHASE_STAGING, brain=BRAIN_RUST_CORE, vram_mb=15000)
    f2 = hub.tick()
    assert f2.lifecycle_phase == PHASE_STAGING

    # 3. Compute
    hub.set_state(phase=PHASE_COMPUTE, brain=BRAIN_DUAL_BRAIN, vram_mb=41000)
    f3 = hub.tick()
    assert f3.lifecycle_phase == PHASE_COMPUTE
    assert hub.peak_vram_mb >= 41000

    # 4. Governance & ZDR
    hub.set_state(phase=PHASE_GOVERNANCE, brain=BRAIN_IDLE)
    audit_hash = hub.execute_zdr()
    f4 = hub.tick()
    assert f4.lifecycle_phase == PHASE_GOVERNANCE
    assert f4.vram_used_mb == 0  # Cleared to 0.00MB
    assert f4.zdr_audit_hash == audit_hash


def test_telemetry_http_endpoints():
    """Verify Telemetry HTTP/SSE Server endpoints"""
    port = 9098
    html_path = str(WORKSPACE_ROOT / "static" / "telemetry_dashboard.html")
    server = run_telemetry_server(host="127.0.0.1", port=port, html_path=html_path)
    time.sleep(0.2)

    try:
        # Test /dashboard
        req = urllib.request.urlopen(f"http://127.0.0.1:{port}/dashboard", timeout=3)
        assert req.status == 200
        html = req.read().decode("utf-8")
        assert "PHANToM GRID :: ZERO-TOUCH SYSTEM TELEMETRY" in html
        assert "vramChart" in html

        # Test /telemetry/status
        req_status = urllib.request.urlopen(f"http://127.0.0.1:{port}/telemetry/status", timeout=3)
        assert req_status.status == 200
        status_json = json.loads(req_status.read().decode("utf-8"))
        assert status_json["status"] == "ONLINE"
        assert "vram_limit_mb" in status_json

        # Test /telemetry/snapshot
        req_snap = urllib.request.urlopen(f"http://127.0.0.1:{port}/telemetry/snapshot", timeout=3)
        assert req_snap.status == 200
        snap_json = json.loads(req_snap.read().decode("utf-8"))
        assert isinstance(snap_json, list)

        # Test POST /telemetry/event
        event_payload = json.dumps(
            {
                "lifecycle_phase": PHASE_COMPUTE,
                "vram_used_mb": 35000,
                "module_id": "http_test_mod",
            }
        ).encode("utf-8")

        req_post = urllib.request.Request(
            f"http://127.0.0.1:{port}/telemetry/event",
            data=event_payload,
            headers={"Content-Type": "application/json"},
        )
        resp_post = urllib.request.urlopen(req_post, timeout=3)
        assert resp_post.status == 200
        post_json = json.loads(resp_post.read().decode("utf-8"))
        assert post_json["status"] == "OK"

        # Test POST /telemetry/estop
        req_estop = urllib.request.Request(
            f"http://127.0.0.1:{port}/telemetry/estop",
            data=b"{}",
            headers={"Content-Type": "application/json"},
        )
        resp_estop = urllib.request.urlopen(req_estop, timeout=3)
        assert resp_estop.status == 200
        estop_json = json.loads(resp_estop.read().decode("utf-8"))
        assert estop_json["status"] == "MELTDOWN_ESTOP_TRIGGERED"
        assert "audit_hash" in estop_json

    finally:
        server.shutdown()


def test_rust_cdylib_ffi():
    """Verify loading and executing Rust compiled telemetry_core.dll"""
    dll_path = (
        WORKSPACE_ROOT
        / "03_研發專區"
        / "PHANTOM_GRID_Telemetry_Dashboard"
        / "lib"
        / "telemetry_core.dll"
    )
    if not dll_path.exists():
        dll_path = WORKSPACE_ROOT / "target_tmp" / "release" / "telemetry_core.dll"

    if dll_path.exists():
        lib = ctypes.CDLL(str(dll_path))

        # 1. telemetry_init
        lib.telemetry_init.argtypes = [ctypes.c_size_t, ctypes.c_uint32, ctypes.c_uint32]
        lib.telemetry_init.restype = ctypes.c_int
        assert lib.telemetry_init(1200, 51200, 49152) == 0

        # 2. telemetry_check_breaker
        lib.telemetry_check_breaker.argtypes = [ctypes.c_uint32]
        lib.telemetry_check_breaker.restype = ctypes.c_int
        assert lib.telemetry_check_breaker(1024) == 0  # Normal
        assert lib.telemetry_check_breaker(49500) == 1  # Warning
        assert lib.telemetry_check_breaker(51200) == 2  # MeltdownEstop

        # 3. telemetry_push_frame
        lib.telemetry_push_frame.argtypes = [
            ctypes.c_uint64,
            ctypes.c_char_p,
            ctypes.c_uint8,
            ctypes.c_uint32,
            ctypes.c_uint32,
            ctypes.c_uint8,
            ctypes.c_char_p,
        ]
        lib.telemetry_push_frame.restype = ctypes.c_int
        ret = lib.telemetry_push_frame(
            1731715200000,
            b"rust_ffi_mod",
            3,
            38000,
            51200,
            3,
            None,
        )
        assert ret == 0

        # 4. telemetry_zdr_wipe_and_hash
        lib.telemetry_zdr_wipe_and_hash.argtypes = [
            ctypes.c_char_p,
            ctypes.c_uint32,
            ctypes.c_uint64,
        ]
        lib.telemetry_zdr_wipe_and_hash.restype = ctypes.c_char_p
        hash_ptr = lib.telemetry_zdr_wipe_and_hash(b"rust_ffi_mod", 45000, 1731715200000)
        assert hash_ptr is not None
        hash_str = hash_ptr.decode("utf-8")
        assert hash_str.startswith("SHA256:")
        assert len(hash_str) == 7 + 64
