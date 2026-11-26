"""ASIL-D 零腦裂狀態機（對齊 SPEC_03）。非法轉移一律拋錯。"""
from enum import Enum


class State(str, Enum):
    STANDBY = "STANDBY"
    INGRESS = "INGRESS"
    SPEC_FIRST = "SPEC_FIRST"
    COMPUTING = "COMPUTING"
    TESTING_GATE = "TESTING_GATE"
    AUDIT_GATE = "AUDIT_GATE"
    DISPATCHED = "DISPATCHED"
    ERROR_CIRCUIT_BREAKER = "ERROR_CIRCUIT_BREAKER"


TRANSITIONS = {
    State.STANDBY: {State.INGRESS},
    State.INGRESS: {State.SPEC_FIRST},
    State.SPEC_FIRST: {State.COMPUTING},
    State.COMPUTING: {State.TESTING_GATE},
    State.TESTING_GATE: {State.AUDIT_GATE, State.ERROR_CIRCUIT_BREAKER},
    State.AUDIT_GATE: {State.DISPATCHED, State.ERROR_CIRCUIT_BREAKER},
    State.ERROR_CIRCUIT_BREAKER: {State.SPEC_FIRST},
    State.DISPATCHED: {State.STANDBY},
}


class IllegalTransition(Exception):
    pass


class StateMachine:
    def __init__(self) -> None:
        self.state = State.STANDBY
        self.history = [State.STANDBY]

    def go(self, target: State) -> State:
        if target not in TRANSITIONS[self.state]:
            raise IllegalTransition(f"{self.state.value} -> {target.value}")
        self.state = target
        self.history.append(target)
        return self.state
