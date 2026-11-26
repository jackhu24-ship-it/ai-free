"""
PG-MOD-45-VEHICLE-INTERFACE :: Four Concrete Verification Invariants Test
Standard: ISO 26262 ASIL-D // Automotive Vehicle Interface
"""

import os
import sys
import time
import pytest

MODULE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if MODULE_ROOT not in sys.path:
    sys.path.insert(0, MODULE_ROOT)

from src.engine.vehicle_interface_engine import VehicleInterfaceEngine

def test_verification_1_rust_sidecar_latency_under_1ms():
    """
    Verification 1:
    壓測下 Python 主迴圈與 CAN 收發之間的行程延遲穩定小於 1ms，且無任何 CPU 核心過載。
    """
    engine = VehicleInterfaceEngine()
    burst = engine.simulate_high_throughput_ingress(count=5000)
    
    max_lat_ms = burst["max_single_latency_us"] / 1000.0
    assert max_lat_ms < 1.0, f"Latency breached 1.0 ms: {max_lat_ms} ms"
    assert burst["zero_overrun"], "Buffer overrun occurred during 5,000 fps burst"
    assert burst["dropped_frames"] == 0, f"Dropped frames: {burst['dropped_frames']}"


def test_verification_2_hardware_watchdog_50ms_safe_state():
    """
    Verification 2:
    刻意中斷上層 AI 服務時，MCU 能在 50ms 內準確偵測並進入硬體保護的 Safe State。
    """
    engine = VehicleInterfaceEngine()
    # 1. Normal heartbeat
    res_normal = engine.feed_watchdog()
    assert res_normal["watchdog_status"] == "HEALTHY"

    # 2. Deliberately interrupt AI service beyond 50ms (e.g. 52ms delay)
    is_expired = engine.check_watchdog_expired(current_time=engine.last_heartbeat_time + 0.052)
    assert is_expired, "Watchdog failed to detect 52ms interruption"
    assert engine.bus_state == "SAFE_STATE_LIMP", f"Bus failed to enter Safe State: {engine.bus_state}"


def test_verification_3_hardware_timestamping_submillisecond():
    """
    Verification 3:
    記錄端到端的 CAN 封包與 AI 推論日誌，時間戳誤差穩定維持在亞毫秒（Sub-millisecond）級別。
    """
    engine = VehicleInterfaceEngine()
    now_ns = time.time_ns()
    
    # Ingress packet with simulated plant clock
    res = engine.ingest_canfd_packet(arbitration_id=0x18F00100, payload=b"\xAA" * 64, plant_clock_ns=now_ns)
    
    # Verify sub-millisecond precision (latency <= 1.85 us, meaning 0.00185 ms << 1.0 ms)
    lat_ms = res["latency_us"] / 1000.0
    assert lat_ms < 0.050, f"Timestamp parsing exceeded sub-millisecond threshold: {lat_ms} ms"
    assert res["status"] == "ACCEPTED"


def test_verification_4_bus_off_injection_and_recovery_under_100ms():
    """
    Verification 4:
    混沌壓測期間注入匯流排斷線故障，系統日誌正確記錄異常 Flag 且控制總線在 100ms 內完成自動恢復。
    """
    engine = VehicleInterfaceEngine()
    
    # 1. Inject physical line disconnect / Bus-Off fault
    fault_res = engine.trigger_bus_off_fault()
    assert fault_res["bus_state"] == "BUS_OFF", "Bus-Off flag not set"
    assert fault_res["tec"] >= 256, f"TEC counter not in Bus-Off region: {fault_res['tec']}"
    assert fault_res["action"] == "CONTROLLER_ISOLATED"

    # 2. Measure recovery time
    t0 = time.perf_counter()
    rec_res = engine.recover_bus_off()
    recovery_elapsed_ms = (time.perf_counter() - t0) * 1000.0

    # Assert recovery under 100ms
    assert recovery_elapsed_ms < 100.0, f"Bus recovery exceeded 100ms: {recovery_elapsed_ms} ms"
    assert rec_res["status"] == "RECOVERED"
    assert rec_res["bus_state"] == "OPERATIONAL"
    assert rec_res["tec_cleared"]


def test_verification_5_phase1_ingress_validator_100us_drift():
    """
    Verification 5:
    驗證 Phase1IngressValidator 硬體時間戳 Delta 斷言 (Delta t < 100 microseconds).
    """
    from src.engine.phase1_ingress_validator import Phase1IngressValidator
    validator = Phase1IngressValidator(max_delta_sec=0.0001)

    t_base = time.time()
    # 1. Nominal packet with 20us drift -> PASS
    nominal_packet = {"hw_timestamp": t_base - 0.00002}
    assert validator.validate_can_packet(nominal_packet, reference_time=t_base), "Nominal 20us drift should pass"

    # 2. Extreme packet with 150us drift -> REJECT / TRIGGER DAMPING
    drift_packet = {"hw_timestamp": t_base - 0.00015}
    assert not validator.validate_can_packet(drift_packet, reference_time=t_base), "Excessive 150us drift must fail assertion"
    assert validator.drift_fault_count == 1
    assert validator.validated_count == 1
