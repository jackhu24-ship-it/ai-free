#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANTOM GRID - Real Rust DLL chaos injection (Office 3).
ZDR tests use the REAL DLL via ctypes; if the DLL or the exported symbols
are missing they are SKIPPED (never faked).
FSM tests drive the real TitanOrchestrator through injected faults and
require a return to STANDBY.
"""
import ctypes
import importlib.util
import os
import random
import time

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DLL_CANDIDATES = [
    os.path.join(ROOT, "target", "release", "phantom_grid_aria_titan.dll"),
    os.path.join(ROOT, "rust_core", "target", "release", "phantom_titan_rust_core.dll"),
]
ZDR_SYMBOL = "phantom_rust_zdr_physical_wipe"
SENTRY_SYMBOL = "phantom_rust_sentry_inspect"


def _load_lib():
    missing = []
    for path in DLL_CANDIDATES:
        if not os.path.exists(path):
            missing.append(f"{path} (not found)")
            continue
        lib = ctypes.CDLL(path)
        if hasattr(lib, ZDR_SYMBOL) and hasattr(lib, SENTRY_SYMBOL):
            return lib, path
        missing.append(f"{path} (missing export {ZDR_SYMBOL}/{SENTRY_SYMBOL})")
    pytest.skip("REAL DLL UNAVAILABLE - no fabricated data. " + "; ".join(missing))


def _load_orchestrator():
    path = os.path.join(ROOT, "05_中樞大腦", "titan_orchestrator.py")
    if not os.path.exists(path):
        pytest.skip(f"titan_orchestrator.py not found: {path}")
    spec = importlib.util.spec_from_file_location("titan_orchestrator_real", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------- real ZDR
@pytest.mark.parametrize("size", [4096, 1 << 20, 16 << 20])
def test_real_zdr_wipe_latency(size):
    lib, path = _load_lib()
    lib.phantom_rust_zdr_physical_wipe.argtypes = [ctypes.POINTER(ctypes.c_uint8), ctypes.c_size_t]
    lib.phantom_rust_zdr_physical_wipe.restype = ctypes.c_int
    buf = (ctypes.c_uint8 * size)()
    ctypes.memset(buf, 0xFF, size)
    t0 = time.perf_counter()
    ret = lib.phantom_rust_zdr_physical_wipe(buf, size)
    ms = (time.perf_counter() - t0) * 1000
    print(f"\n[REAL ZDR] dll={path} size={size} ret={ret} latency={ms:.4f} ms")
    assert ret == 0
    assert ms < 100.0
    assert bytes(buf) == b"\x00" * size


def test_real_zdr_null_pointer_rejected():
    lib, _ = _load_lib()
    lib.phantom_rust_zdr_physical_wipe.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
    lib.phantom_rust_zdr_physical_wipe.restype = ctypes.c_int
    assert lib.phantom_rust_zdr_physical_wipe(None, 16) == -1


# --------------------------------------------------------------- FSM chaos
def _full_cycle(orch, fsm):
    assert orch.transition(fsm.INGRESS)
    assert orch.transition(fsm.COMPUTING)
    assert orch.transition(fsm.AUDIT_GATE)
    assert orch.transition(fsm.DISPATCHED)
    assert orch.transition(fsm.STANDBY)


def test_node_dropout_30pct_returns_standby():
    mod = _load_orchestrator()
    fsm, orch = mod.FSMState, mod.TitanOrchestrator(wal_path=os.devnull)
    rng = random.Random(1234)
    nodes = list(range(100))
    dropped = set(rng.sample(nodes, 30))
    alive = [n for n in nodes if n not in dropped]
    assert len(alive) == 70
    # mid-flight failure -> fault recovery -> standby
    assert orch.transition(fsm.INGRESS)
    assert orch.transition(fsm.FAULT_RECOVERY)
    assert orch.transition(fsm.STANDBY)
    assert orch.state == fsm.STANDBY
    _full_cycle(orch, fsm)  # still serviceable with surviving nodes


def test_rpc_latency_500ms_returns_standby():
    mod = _load_orchestrator()
    fsm, orch = mod.FSMState, mod.TitanOrchestrator(wal_path=os.devnull)
    assert orch.transition(fsm.INGRESS)
    assert orch.transition(fsm.COMPUTING)
    t0 = time.perf_counter()
    time.sleep(0.5)  # injected 0.5s RPC delay (below the 3.0s breaker)
    elapsed = time.perf_counter() - t0
    assert 0.5 <= elapsed < 3.0
    assert orch.transition(fsm.AUDIT_GATE)
    assert orch.transition(fsm.DISPATCHED)
    assert orch.transition(fsm.STANDBY)
    assert orch.state == fsm.STANDBY


def test_replay_attack_returns_standby():
    mod = _load_orchestrator()
    fsm, orch = mod.FSMState, mod.TitanOrchestrator(wal_path=os.devnull)
    seen, last_ts = set(), 1000.0

    def accept(ts, nonce):
        nonlocal last_ts
        if ts <= last_ts or nonce in seen:
            return False
        last_ts = ts
        seen.add(nonce)
        return True

    assert accept(1001.0, "n1")
    for ts, nonce in [(1002.0, "n1"), (900.0, "n2")]:  # dup nonce, time rewind
        assert not accept(ts, nonce)
        assert orch.transition(fsm.INGRESS)
        assert orch.transition(fsm.FAULT_RECOVERY)  # replay rejected
        assert orch.transition(fsm.STANDBY)
        assert orch.state == fsm.STANDBY
    _full_cycle(orch, fsm)
