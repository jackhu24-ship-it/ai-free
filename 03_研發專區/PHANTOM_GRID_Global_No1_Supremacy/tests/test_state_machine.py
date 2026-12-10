import pytest
from runner import IllegalTransition, State, StateMachine

HAPPY = [State.INGRESS, State.SPEC_FIRST, State.COMPUTING, State.TESTING_GATE,
         State.AUDIT_GATE, State.DISPATCHED, State.STANDBY]


def test_happy_path():
    sm = StateMachine()
    for s in HAPPY:
        sm.go(s)
    assert sm.state == State.STANDBY


def test_cannot_skip_spec_first():
    sm = StateMachine()
    sm.go(State.INGRESS)
    with pytest.raises(IllegalTransition):
        sm.go(State.COMPUTING)


def test_error_returns_to_spec_first():
    sm = StateMachine()
    for s in [State.INGRESS, State.SPEC_FIRST, State.COMPUTING, State.TESTING_GATE,
              State.ERROR_CIRCUIT_BREAKER, State.SPEC_FIRST]:
        sm.go(s)
    assert sm.state == State.SPEC_FIRST


def test_cannot_dispatch_without_audit():
    sm = StateMachine()
    for s in [State.INGRESS, State.SPEC_FIRST, State.COMPUTING, State.TESTING_GATE]:
        sm.go(s)
    with pytest.raises(IllegalTransition):
        sm.go(State.DISPATCHED)
