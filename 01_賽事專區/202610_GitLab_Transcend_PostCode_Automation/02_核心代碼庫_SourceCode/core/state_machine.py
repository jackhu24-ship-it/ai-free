# -*- coding: utf-8 -*-
"""
PHANToM Grid :: ASIL-D Deterministic State Machine for Post-Code Automation
Drawer: 02_核心代碼庫_SourceCode/core/state_machine.py
Standard: Automotive ASIL-D Zero Split-Brain FSM
"""

import enum
import time


class State(enum.Enum):
    STANDBY = "STANDBY"
    INGRESS = "INGRESS"
    STAGING = "STAGING"
    COMPUTING = "COMPUTING"
    AUDIT_GATE = "AUDIT_GATE"
    DISPATCHED = "DISPATCHED"
    ESTOP_LOCKDOWN = "ESTOP_LOCKDOWN"


class DeterministicFSM:
    VALID_TRANSITIONS = {
        State.STANDBY: [State.INGRESS, State.ESTOP_LOCKDOWN],
        State.INGRESS: [State.STAGING, State.ESTOP_LOCKDOWN],
        State.STAGING: [State.COMPUTING, State.ESTOP_LOCKDOWN],
        State.COMPUTING: [State.AUDIT_GATE, State.ESTOP_LOCKDOWN],
        State.AUDIT_GATE: [State.DISPATCHED, State.ESTOP_LOCKDOWN],
        State.DISPATCHED: [State.STANDBY],
        State.ESTOP_LOCKDOWN: [State.STANDBY]
    }

    def __init__(self):
        self.current_state = State.STANDBY
        self.history = []

    def transition_to(self, new_state: State) -> bool:
        if new_state in self.VALID_TRANSITIONS.get(self.current_state, []):
            self.history.append((self.current_state, new_state, time.perf_counter()))
            self.current_state = new_state
            return True
        raise RuntimeError(f"Illegal ASIL-D split-brain transition attempt: {self.current_state} -> {new_state}")

    def reset(self):
        self.current_state = State.STANDBY
        self.history.clear()
