# -*- coding: utf-8 -*-
"""Unit tests for TitanOrchestrator optional anti-replay anchor (nonce/timestamp)."""
import importlib.util
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _mod():
    path = os.path.join(ROOT, "05_中樞大腦", "titan_orchestrator.py")
    spec = importlib.util.spec_from_file_location("titan_orch_anchor", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _orch():
    m = _mod()
    return m, m.TitanOrchestrator(wal_path=os.devnull)


def test_default_no_anchor_unchanged():
    m, o = _orch()
    for _ in range(3):
        r = o.execute_request("quant backtest")
        assert r["status"] == "SUCCESS" and o.state == m.FSMState.STANDBY


def test_valid_anchors_accepted():
    m, o = _orch()
    assert o.execute_request("x", anchor={"nonce": "a", "timestamp": 1.0})["status"] == "SUCCESS"
    assert o.execute_request("x", anchor={"nonce": "b", "timestamp": 2.0})["status"] == "SUCCESS"
    assert o.state == m.FSMState.STANDBY


def test_duplicate_nonce_rejected_and_recovers():
    m, o = _orch()
    assert o.execute_request("x", anchor={"nonce": "a", "timestamp": 1.0})["status"] == "SUCCESS"
    r = o.execute_request("x", anchor={"nonce": "a", "timestamp": 2.0})
    assert r["status"] == "REPLAY_REJECTED"
    assert o.state == m.FSMState.STANDBY
    assert any(w["event"] == "STATE_TRANSITION_TO_FAULT_RECOVERY" for w in o.wal_history)
    assert o.execute_request("x")["status"] == "SUCCESS"


def test_time_rewind_rejected_and_rejection_does_not_poison_state():
    m, o = _orch()
    assert o.execute_request("x", anchor={"nonce": "a", "timestamp": 10.0})["status"] == "SUCCESS"
    assert o.execute_request("x", anchor={"nonce": "b", "timestamp": 5.0})["status"] == "REPLAY_REJECTED"
    assert o.execute_request("x", anchor={"nonce": "b", "timestamp": 11.0})["status"] == "SUCCESS"
    assert o.state == m.FSMState.STANDBY


def test_malformed_anchor_rejected():
    m, o = _orch()
    assert o.execute_request("x", anchor={"nonce": "", "timestamp": 1.0})["status"] == "REPLAY_REJECTED"
    assert o.execute_request("x", anchor={"timestamp": 1.0})["status"] == "REPLAY_REJECTED"
    assert o.state == m.FSMState.STANDBY
