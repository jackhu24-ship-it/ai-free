"""Z3 形式化檢查測試：含「變異測試」確認檢查器真的抓得到錯。"""
import copy
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "02_SourceCode" / "track_b_core" / "gear3_formal_verifier"))
pytest.importorskip("z3")
import z3_state_machine_proof as zp  # noqa: E402
from circuit_breaker import CircuitBreakerTripped, check_vram  # noqa: E402,F401
from runner import TRANSITIONS, IllegalTransition, State, StateMachine  # noqa: E402


def test_real_table_all_properties_proved():
    res = zp.check_all()
    assert len(res) == 8
    assert all(res.values()), {k: v for k, v in res.items() if not v}


def _mutant(add=(), remove=()):
    t = copy.deepcopy(TRANSITIONS)
    for a, b in add:
        t[a] = set(t[a]) | {b}
    for a, b in remove:
        t[a] = set(t[a]) - {b}
    return t


def test_mutant_skip_audit_is_caught():
    res = zp.check_all(_mutant(add=[(State.STANDBY, State.DISPATCHED)]))
    assert res["P1_dispatch_only_from_audit"] is False
    assert res["P7_no_dispatch_without_testing_gate"] is False
    assert res["P8_no_dispatch_without_audit_gate"] is False


def test_mutant_testing_straight_to_dispatch_is_caught():
    res = zp.check_all(_mutant(add=[(State.TESTING_GATE, State.DISPATCHED)]))
    assert res["P1_dispatch_only_from_audit"] is False
    assert res["P8_no_dispatch_without_audit_gate"] is False


def test_mutant_deadlock_is_caught():
    res = zp.check_all(_mutant(remove=[(State.DISPATCHED, State.STANDBY)]))
    assert res["P6_all_states_can_return_to_standby"] is False
    t = _mutant(remove=[(State.DISPATCHED, State.STANDBY)])
    t[State.DISPATCHED] = set()
    assert zp.check_all(t)["P4_no_deadlock"] is False


def test_mutant_error_skips_spec_is_caught():
    res = zp.check_all(_mutant(add=[(State.ERROR_CIRCUIT_BREAKER, State.COMPUTING)]))
    assert res["P3_error_exits_only_to_spec_first"] is False
    assert res["P2_computing_only_from_spec_first"] is False


def test_model_matches_runtime_behavior():
    """差分測試：對所有 (s,t)，模型說可轉移 <=> StateMachine.go 實際不拋錯。"""
    for s in State:
        for t in State:
            sm = StateMachine()
            sm.state = s
            try:
                sm.go(t)
                runtime_ok = True
            except IllegalTransition:
                runtime_ok = False
            assert runtime_ok == (t in TRANSITIONS[s]), (s, t)


@pytest.mark.parametrize("used", [0.0, 49.999, 50.0, 50.0001, 80.0])
def test_breaker_boundary_matches_spec(used):
    tripped = False
    try:
        check_vram(used)
    except CircuitBreakerTripped:
        tripped = True
    assert tripped == (used > 50.0)
