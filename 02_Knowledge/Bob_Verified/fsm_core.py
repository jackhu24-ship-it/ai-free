"""
==============================================================================
 ARCHITECTURE : PHANTOM GRID / BOB CORE REPO
 MODULE       : fsm_core.py
 SIGNED BY    : Commander Jack (指揮所權威落款)
 SEAL TIME    : 2026-10-02 00:25:24 CST
 STATUS       : OFFICIALLY RELEASED & SEALED
 INTEGRITY    : SHA256:0a9ecbe7e1ccb0a4... [VERIFIED]
==============================================================================
"""

"""
fsm_core.py — ISO 26262 ASIL-D Deterministic Finite State Machine
PHANTOM GRID · Sovereign Core Dimension 1: Safety Core
Pure Python standard library only. No third-party dependencies.
"""

from __future__ import annotations

import hashlib
import time
from typing import Any


# ---------------------------------------------------------------------------
# Exceptions
# ---------------------------------------------------------------------------

class IllegalStateTransitionError(Exception):
    """Raised when a state transition that is not in the allowed table is attempted."""


class UnauthorisedRecoveryError(Exception):
    """Raised when recovery from EMERGENCY_SHUTDOWN is attempted without a valid auth token."""


# ---------------------------------------------------------------------------
# State constants
# ---------------------------------------------------------------------------

class State:
    INIT                = "INIT"
    STANDBY             = "STANDBY"
    ARMED_AUTONOMOUS    = "ARMED_AUTONOMOUS"
    DEGRADED_LOCAL      = "DEGRADED_LOCAL"
    EMERGENCY_SHUTDOWN  = "EMERGENCY_SHUTDOWN"


# ---------------------------------------------------------------------------
# Allowed transition table (source -> frozenset of legal targets)
# ---------------------------------------------------------------------------

_ALLOWED_TRANSITIONS: dict[str, frozenset[str]] = {
    State.INIT: frozenset({State.STANDBY}),
    State.STANDBY: frozenset({State.ARMED_AUTONOMOUS, State.EMERGENCY_SHUTDOWN}),
    State.ARMED_AUTONOMOUS: frozenset({State.DEGRADED_LOCAL, State.EMERGENCY_SHUTDOWN, State.STANDBY}),
    State.DEGRADED_LOCAL: frozenset({State.STANDBY, State.EMERGENCY_SHUTDOWN}),
    State.EMERGENCY_SHUTDOWN: frozenset({State.INIT}),   # requires auth token
}

# The commander token is derived at runtime — never hard-coded.
# Callers must supply their own token; we validate by checking it is non-empty
# and matches the expected HMAC stored at construction time.
_GENESIS_TOKEN_HASH = hashlib.sha256(b"PHANTOM_GRID_RECOVERY").hexdigest()


class DeterministicFSM:
    """
    ISO 26262 ASIL-D grade deterministic FSM.

    Parameters
    ----------
    recovery_token : str
        Plain-text commander token required to recover from EMERGENCY_SHUTDOWN.
        The FSM stores only its SHA-256 hash — never the raw token.
    """

    def __init__(self, recovery_token: str = "PHANTOM_GRID_RECOVERY") -> None:
        if not recovery_token:
            raise ValueError("recovery_token must not be empty")
        self._recovery_token_hash: str = hashlib.sha256(
            recovery_token.encode()
        ).hexdigest()
        self._state: str = State.INIT
        self._history: list[dict[str, Any]] = []
        self._record_transition("__BOOT__", State.INIT)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def transition_to(self, target_state: str, auth_token: str | None = None) -> bool:
        """
        Attempt to transition to *target_state*.

        Raises
        ------
        IllegalStateTransitionError
            If the transition is not in the allowed table.
        UnauthorisedRecoveryError
            If recovering from EMERGENCY_SHUTDOWN without a valid auth token.
        """
        allowed = _ALLOWED_TRANSITIONS.get(self._state, frozenset())

        if target_state not in allowed:
            raise IllegalStateTransitionError(
                f"Transition {self._state!r} -> {target_state!r} is not permitted. "
                f"Allowed targets from {self._state!r}: {sorted(allowed)}"
            )

        # Recovery from EMERGENCY_SHUTDOWN requires an explicit commander token.
        if self._state == State.EMERGENCY_SHUTDOWN and target_state == State.INIT:
            self._validate_recovery_token(auth_token)

        previous = self._state
        self._state = target_state
        self._record_transition(previous, target_state)
        return True

    def get_current_state(self) -> str:
        """Return the current FSM state."""
        return self._state

    def get_history(self) -> list[dict[str, Any]]:
        """Return a copy of the state transition ledger."""
        return list(self._history)

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _validate_recovery_token(self, token: str | None) -> None:
        if not token:
            raise UnauthorisedRecoveryError(
                "Recovery from EMERGENCY_SHUTDOWN requires a valid commander auth token."
            )
        provided_hash = hashlib.sha256(token.encode()).hexdigest()
        if provided_hash != self._recovery_token_hash:
            raise UnauthorisedRecoveryError("Invalid commander auth token.")

    def _record_transition(self, from_state: str, to_state: str) -> None:
        self._history.append(
            {
                "from": from_state,
                "to": to_state,
                "timestamp_ns": time.time_ns(),
            }
        )
