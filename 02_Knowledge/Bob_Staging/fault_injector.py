"""
fault_injector.py — Chaos Jitter & Bit-Flip Simulator.

Provides deterministic-seeded fault injection for testing edge-resilience
pipelines.  Each call to ``corrupt_hex_payload`` flips exactly one random
byte in the supplied hex string (XOR 0xFF) and returns a simulated network
jitter value drawn from [30.0, 60.0] ms.

No external dependencies — uses only ``random`` from the standard library.
"""
from __future__ import annotations

import random
from typing import Tuple

_XOR_MASK: int = 0xFF
_JITTER_LOW_MS: float = 30.0
_JITTER_HIGH_MS: float = 60.0


class ChaosFaultInjector:
    """Injects single-byte bit-flip faults and simulates network jitter.

    Parameters
    ----------
    seed:
        Optional integer seed for the internal :class:`random.Random`
        instance.  Supply a fixed value in tests to obtain deterministic
        results.
    """

    def __init__(self, seed: int | None = None) -> None:
        self._rng = random.Random(seed)

    # ------------------------------------------------------------------
    # Fault injection
    # ------------------------------------------------------------------

    def corrupt_hex_payload(self, raw_hex: str) -> Tuple[str, str]:
        """Flip one random byte in *raw_hex* and generate a jitter value.

        Parameters
        ----------
        raw_hex:
            Even-length hex string representing a binary payload
            (e.g. ``"deadbeef"``).  Case-insensitive on input;
            lower-case hex on output.

        Returns
        -------
        Tuple[str, str]
            ``(corrupted_hex, jitter_ms_str)`` where *corrupted_hex* is the
            mutated payload and *jitter_ms_str* is the jitter in milliseconds
            formatted to six decimal places (e.g. ``"42.318471"``).

        Raises
        ------
        ValueError
            If *raw_hex* is empty or has an odd number of characters.
        """
        if not raw_hex:
            raise ValueError("raw_hex must be a non-empty hex string")
        normalised = raw_hex.lower()
        if len(normalised) % 2 != 0:
            raise ValueError("raw_hex must have an even number of characters")

        # Parse into a mutable list of integer byte values.
        byte_values = [int(normalised[i : i + 2], 16) for i in range(0, len(normalised), 2)]

        # Flip exactly one random byte.
        flip_index = self._rng.randrange(len(byte_values))
        byte_values[flip_index] ^= _XOR_MASK

        corrupted_hex = "".join(f"{b:02x}" for b in byte_values)

        # Jitter in [30.0, 60.0] ms.
        jitter_ms = self._rng.uniform(_JITTER_LOW_MS, _JITTER_HIGH_MS)
        jitter_str = f"{jitter_ms:.6f}"

        return corrupted_hex, jitter_str
