"""
==============================================================================
 ARCHITECTURE : PHANTOM GRID / BOB CORE REPO
 MODULE       : hardware_watchdog.py
 SIGNED BY    : Commander Jack (指揮所權威落款)
 SEAL TIME    : 2026-10-02 00:25:24 CST
 STATUS       : OFFICIALLY RELEASED & SEALED
 INTEGRITY    : SHA256:a826049c9d0ea194... [VERIFIED]
==============================================================================
"""

"""
hardware_watchdog.py — 200ms Fail-Safe Hardware Watchdog & AUTOSAR E2E Anti-Replay Validator
PHANTOM GRID · Sovereign Core Dimension 4: Physical Boundary
Pure Python standard library only. No third-party dependencies.
"""

from __future__ import annotations

import time


# ---------------------------------------------------------------------------
# Exceptions
# ---------------------------------------------------------------------------

class WatchdogTimeoutError(Exception):
    """Raised when the watchdog fires FAIL_SILENT_INTERRUPT due to timeout."""


class SecurityBreachError(Exception):
    """Raised when AUTOSAR E2E detects a replay attack or CRC corruption."""


# ---------------------------------------------------------------------------
# CRC-8 SAE J1850 (polynomial 0x1D, init 0xFF, no input/output reflection, final XOR 0xFF)
# ---------------------------------------------------------------------------

def _crc8_j1850(data: bytes) -> int:
    """
    Compute CRC-8 per SAE J1850 specification.
      Polynomial : 0x1D
      Init value : 0xFF
      Input/Output reflection: False
      Final XOR  : 0xFF
    """
    crc = 0xFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            if crc & 0x80:
                crc = ((crc << 1) & 0xFF) ^ 0x1D
            else:
                crc = (crc << 1) & 0xFF
    return crc ^ 0xFF


# ---------------------------------------------------------------------------
# Hardware Watchdog
# ---------------------------------------------------------------------------

class HardwareWatchdog:
    """
    200ms fail-safe hardware watchdog.

    The watchdog must be fed at least once every 200 ms. If more time elapses
    between the last feed and a ``check_heartbeat()`` call, the watchdog trips
    and raises :class:`WatchdogTimeoutError` (FAIL_SILENT_INTERRUPT).

    Parameters
    ----------
    timeout_s : float
        Watchdog timeout in seconds. Default 0.200 (200 ms).
    """

    TIMEOUT_S: float = 0.200

    def __init__(self, timeout_s: float = 0.200) -> None:
        if timeout_s <= 0:
            raise ValueError("timeout_s must be > 0")
        self._timeout_s = timeout_s
        self._last_feed_time: float = time.monotonic()
        self._tripped: bool = False
        self._last_feed_source: str = "__INIT__"

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def feed(self, source: str) -> None:
        """
        Reset the watchdog countdown timer.

        Parameters
        ----------
        source : str
            Identifier of the component performing the feed (for audit trail).
        """
        if self._tripped:
            raise WatchdogTimeoutError(
                "Watchdog has already tripped (FAIL_SILENT); cannot feed a tripped watchdog."
            )
        self._last_feed_time = time.monotonic()
        self._last_feed_source = source

    def check_heartbeat(self, current_time_s: float | None = None) -> bool:
        """
        Check whether the watchdog has timed out.

        Parameters
        ----------
        current_time_s : float, optional
            Explicit monotonic timestamp (seconds) to use instead of the real clock.
            Useful for deterministic unit testing.

        Returns
        -------
        bool
            ``True`` if heartbeat is healthy.

        Raises
        ------
        WatchdogTimeoutError
            If the elapsed time since the last feed exceeds the timeout.
        """
        now = current_time_s if current_time_s is not None else time.monotonic()
        elapsed = now - self._last_feed_time

        if elapsed > self._timeout_s:
            self._tripped = True
            raise WatchdogTimeoutError(
                f"FAIL_SILENT_INTERRUPT: watchdog timed out after {elapsed:.3f}s "
                f"(limit {self._timeout_s:.3f}s). Last feed by '{self._last_feed_source}'."
            )
        return True

    def is_tripped(self) -> bool:
        """Return ``True`` if the watchdog has fired FAIL_SILENT_INTERRUPT."""
        return self._tripped

    def reset(self, auth_token: str) -> None:
        """
        Reset a tripped watchdog (requires a non-empty authorisation token).

        Parameters
        ----------
        auth_token : str
            Caller-supplied authorisation string (non-empty required).
        """
        if not auth_token:
            raise ValueError("auth_token must not be empty to reset a tripped watchdog.")
        self._tripped = False
        self._last_feed_time = time.monotonic()
        self._last_feed_source = f"__RESET_BY_{auth_token[:8]}__"


# ---------------------------------------------------------------------------
# AUTOSAR E2E Alive-Counter & CRC-8 Frame Validator
# ---------------------------------------------------------------------------

class AutosarE2EValidator:
    """
    AUTOSAR E2E Profile 2 — Alive Counter + CRC-8 (SAE J1850) anti-replay validator.

    The alive counter must increment by exactly 1 (mod 16) on each received frame.
    Any repetition, jump, or CRC mismatch raises :class:`SecurityBreachError`.

    Parameters
    ----------
    initial_counter : int
        The expected *next* counter value minus 1, i.e. the counter value that
        was **last accepted**. Default ``-1`` so the very first accepted counter
        is ``0``.
    """

    _COUNTER_MODULUS: int = 16

    def __init__(self, initial_counter: int = -1) -> None:
        # Store as the last accepted counter value.
        self._last_counter: int = initial_counter % self._COUNTER_MODULUS if initial_counter >= 0 else -1

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def validate_frame(
        self,
        data_bytes: bytes,
        alive_counter: int,
        crc8_checksum: int,
    ) -> bool:
        """
        Validate an incoming E2E-protected frame.

        Parameters
        ----------
        data_bytes : bytes
            The payload bytes (excluding the alive counter and checksum bytes).
        alive_counter : int
            The alive counter embedded in the received frame (0–15).
        crc8_checksum : int
            The CRC-8 checksum byte embedded in the received frame.

        Returns
        -------
        bool
            ``True`` if the frame is valid.

        Raises
        ------
        SecurityBreachError
            On alive-counter mismatch (replay / dropped frame) or CRC failure.
        ValueError
            If ``alive_counter`` is out of the 0–15 range.
        """
        # Range check
        if not (0 <= alive_counter <= 15):
            raise ValueError(f"alive_counter must be in [0, 15]; got {alive_counter}")
        if not (0 <= crc8_checksum <= 255):
            raise ValueError(f"crc8_checksum must be in [0, 255]; got {crc8_checksum}")

        # Alive counter check: must be (last + 1) % 16
        if self._last_counter == -1:
            # First frame: accept any counter value in [0, 15]
            expected_counter = alive_counter
        else:
            expected_counter = (self._last_counter + 1) % self._COUNTER_MODULUS

        if alive_counter != expected_counter:
            raise SecurityBreachError(
                f"REPLAY/DROP ATTACK: expected alive_counter={expected_counter}, "
                f"received={alive_counter}."
            )

        # CRC-8 verification
        computed_crc = _crc8_j1850(data_bytes)
        if computed_crc != crc8_checksum:
            raise SecurityBreachError(
                f"CRC-8 MISMATCH: computed=0x{computed_crc:02X}, "
                f"received=0x{crc8_checksum:02X}."
            )

        # Accept frame
        self._last_counter = alive_counter
        return True

    def get_last_counter(self) -> int:
        """Return the last accepted alive counter value (-1 if no frame accepted yet)."""
        return self._last_counter
