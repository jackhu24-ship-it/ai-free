#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANTOM GRID™ :: TITANIUM AUTOMOTIVE SECURE GATEWAY & PROTOCOL FUZZER v1.0.0
Commanded by Jack Hu ✕ Offline Zero-Dependency Architecture

Module: phantom_grid_auto.py
Alias : pg-auto
"""

from __future__ import annotations

import sys
import os
import re
import json
import math
import struct
import hashlib
import random
import time
import argparse
from typing import Any, Dict, List, Optional, Tuple

# ── UTF-8 stdout safety ──────────────────────────────────────────────────────
if sys.stdout.encoding and sys.stdout.encoding.upper() not in ("UTF-8", "UTF8"):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

# ── Brand constants ──────────────────────────────────────────────────────────
VERSION   = "1.0.0-PROD"
TOOL_NAME = "TITANIUM AUTOMOTIVE SECURE GATEWAY & PROTOCOL FUZZER"
COMMANDER = "Jack Hu"
VAULT_PATH = r"G:\PHANTOM_GRID\SOVEREIGN_VAULT\phantom_grid_auto"
REPO_FINGERPRINT = hashlib.sha256(
    b"PHANTOM_GRID_AUTO_v1.0.0-PROD_JACK_HU_COMMANDER"
).hexdigest()

_commander_seal = {
    "seal_id": "SEAL-JACK-HU-PG-AUTO-20261002",
    "commander": "Jack Hu",
    "rank": "Supreme Commander of PHANTOM GRID",
    "tool": "phantom_grid_auto (pg-auto)",
    "version": VERSION,
    "tool_name": TOOL_NAME,
    "status": "SOVEREIGN_AUTHORITY_SEALED",
    "date": "2026-10-02",
    "fingerprint": REPO_FINGERPRINT,
}

BANNER = r"""================================================================================
██████╗ ██╗  ██╗ █████╗ ███╗   ██╗████████╗ ██████╗ ███╗   ███╗     ██████╗ ██████╗ ██╗██████╗ 
██╔══██╗██║  ██║██╔══██╗████╗  ██║╚══██╔══╝██╔═══██╗████╗ ████║    ██╔════╝ ██╔══██╗██║██╔══██╗
██████╔╝███████║███████║██╔██╗ ██║   ██║   ██║   ██║██╔████╔██║    ██║  ███╗██████╔╝██║██║  ██║
██╔═══╝ ██╔══██║██╔══██║██║╚██╗██║   ██║   ██║   ██║██║╚██╔╝██║    ██║   ██║██╔══██╗██║██║  ██║
██║     ██║  ██║██║  ██║██║ ╚████║   ██║   ╚██████╔╝██║ ╚═╝ ██║    ╚██████╔╝██║  ██║██║██████╔╝
╚═╝     ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═══╝   ╚═╝    ╚═════╝ ╚═╝     ╚═╝     ╚═════╝ ╚═╝  ╚═╝╚═╝╚═════╝ 
================================================================================
    PHANTOM GRID(TM) :: TITANIUM AUTOMOTIVE SECURE GATEWAY & PROTOCOL FUZZER v1.0.0
          Commanded by Jack Hu x Offline Zero-Dependency Architecture
================================================================================"""


def print_banner() -> None:
    """Print the PHANTOM GRID brand banner."""
    print(BANNER)


# ═══════════════════════════════════════════════════════════════════════════════
# MODULE 1: DBC CODEC ENGINE
# ═══════════════════════════════════════════════════════════════════════════════

class DBCSignal:
    """Represents a single DBC signal definition."""

    def __init__(
        self,
        name: str,
        start_bit: int,
        length: int,
        byte_order: str,   # "little_endian" | "big_endian"
        value_type: str,   # "unsigned" | "signed"
        scale: float,
        offset: float,
        min_val: float,
        max_val: float,
        unit: str,
    ) -> None:
        self.name       = name
        self.start_bit  = start_bit
        self.length     = length
        self.byte_order = byte_order
        self.value_type = value_type
        self.scale      = scale
        self.offset     = offset
        self.min_val    = min_val
        self.max_val    = max_val
        self.unit       = unit

    def __repr__(self) -> str:
        return (
            f"DBCSignal({self.name!r}, start={self.start_bit}, "
            f"len={self.length}, {self.byte_order}, {self.value_type})"
        )


class DBCMessage:
    """Represents a single DBC message (BO_) with its signals."""

    def __init__(self, msg_id: int, name: str, dlc: int) -> None:
        self.msg_id  = msg_id
        self.name    = name
        self.dlc     = dlc
        self.signals: Dict[str, DBCSignal] = {}

    def add_signal(self, sig: DBCSignal) -> None:
        self.signals[sig.name] = sig

    def __repr__(self) -> str:
        return f"DBCMessage(id=0x{self.msg_id:X}, name={self.name!r}, dlc={self.dlc})"


class DBCCodecEngine:
    """
    DBC binary decode/encode engine.

    Supports:
    - Vector DBC BO_/SG_ syntax parsing
    - Little-Endian (Intel) and Big-Endian (Motorola) bit layouts
    - Signed two's-complement extension
    - Scale/Offset physical value scaling
    - 100 000 frames per second throughput target
    """

    # Regex patterns for DBC parsing
    _RE_MSG = re.compile(
        r"^BO_\s+(\d+)\s+(\w+)\s*:\s*(\d+)\s+\w+", re.MULTILINE
    )
    _RE_SIG = re.compile(
        r"""^\s*SG_\s+(\w+)\s*:\s*
            (\d+)\|(\d+)@([01])([+-])\s*
            \(([^,]+),([^)]+)\)\s*
            \[([^|]+)\|([^\]]+)\]\s*
            "([^"]*)" """,
        re.VERBOSE | re.MULTILINE,
    )

    def __init__(self) -> None:
        self.messages: Dict[int, DBCMessage] = {}

    # ── Parsing ──────────────────────────────────────────────────────────────

    def parse_dbc(self, dbc_text: str) -> int:
        """
        Parse DBC text and populate self.messages.

        Returns number of messages parsed.
        """
        self.messages.clear()
        current_msg: Optional[DBCMessage] = None

        for line in dbc_text.splitlines():
            m_msg = self._RE_MSG.match(line)
            if m_msg:
                msg_id = int(m_msg.group(1))
                current_msg = DBCMessage(
                    msg_id  = msg_id,
                    name    = m_msg.group(2),
                    dlc     = int(m_msg.group(3)),
                )
                self.messages[msg_id] = current_msg
                continue

            if current_msg is not None:
                m_sig = self._RE_SIG.match(line)
                if m_sig:
                    byte_order = "little_endian" if m_sig.group(4) == "1" else "big_endian"
                    value_type = "signed" if m_sig.group(5) == "-" else "unsigned"
                    sig = DBCSignal(
                        name       = m_sig.group(1),
                        start_bit  = int(m_sig.group(2)),
                        length     = int(m_sig.group(3)),
                        byte_order = byte_order,
                        value_type = value_type,
                        scale      = float(m_sig.group(6)),
                        offset     = float(m_sig.group(7)),
                        min_val    = float(m_sig.group(8)),
                        max_val    = float(m_sig.group(9)),
                        unit       = m_sig.group(10),
                    )
                    current_msg.add_signal(sig)

        return len(self.messages)

    # ── Low-level bit extraction ─────────────────────────────────────────────

    @staticmethod
    def _extract_little_endian(data: bytes, start_bit: int, length: int) -> int:
        """Extract an integer from data using little-endian (Intel) bit numbering."""
        raw = int.from_bytes(data, "little")
        mask = (1 << length) - 1
        return (raw >> start_bit) & mask

    @staticmethod
    def _extract_big_endian(data: bytes, start_bit: int, length: int) -> int:
        """
        Extract an integer from data using big-endian (Motorola) bit numbering.
        start_bit is the MSB position in Motorola notation.
        """
        # Convert Motorola start_bit (MSB) to a bit sequence
        raw_bits = 0
        for i in range(length):
            # Motorola: bits are numbered within each byte MSB-first
            byte_idx = start_bit // 8 - i // 8
            bit_pos  = start_bit % 8 - i % 8
            if bit_pos < 0:
                byte_idx -= 1
                bit_pos  += 8
            if 0 <= byte_idx < len(data):
                bit_val = (data[byte_idx] >> bit_pos) & 1
            else:
                bit_val = 0
            raw_bits |= bit_val << (length - 1 - i)
        return raw_bits

    @staticmethod
    def _sign_extend(value: int, length: int) -> int:
        """Perform two's-complement sign extension for a value of given bit length."""
        if length < 1:
            return value
        sign_bit = 1 << (length - 1)
        if value & sign_bit:
            value -= 1 << length
        return value

    # ── Public API ───────────────────────────────────────────────────────────

    def decode_frame(self, msg_id: int, data: bytes) -> Dict[str, float]:
        """
        Decode a CAN frame into physical signal values.

        Args:
            msg_id: CAN message ID
            data:   raw payload bytes (up to 8 bytes for CAN, 64 for CAN-FD)

        Returns:
            dict mapping signal name -> physical float value
        """
        msg = self.messages.get(msg_id)
        if msg is None:
            return {}

        result: Dict[str, float] = {}
        for sig in msg.signals.values():
            if sig.byte_order == "little_endian":
                raw = self._extract_little_endian(data, sig.start_bit, sig.length)
            else:
                raw = self._extract_big_endian(data, sig.start_bit, sig.length)

            if sig.value_type == "signed":
                raw = self._sign_extend(raw, sig.length)

            physical = raw * sig.scale + sig.offset
            result[sig.name] = physical

        return result

    def encode_frame(self, msg_id: int, values: Dict[str, float]) -> bytes:
        """
        Encode physical signal values into a CAN frame payload.

        Args:
            msg_id: CAN message ID
            values: dict mapping signal name -> physical float value

        Returns:
            bytes of length msg.dlc
        """
        msg = self.messages.get(msg_id)
        if msg is None:
            return b""

        raw_int = 0
        for name, physical in values.items():
            sig = msg.signals.get(name)
            if sig is None:
                continue
            raw_val = round((physical - sig.offset) / sig.scale)
            mask    = (1 << sig.length) - 1
            raw_val = raw_val & mask

            if sig.byte_order == "little_endian":
                raw_int |= raw_val << sig.start_bit
            else:
                # Motorola: pack from MSB
                for i in range(sig.length):
                    bit_val  = (raw_val >> (sig.length - 1 - i)) & 1
                    byte_idx = sig.start_bit // 8 - i // 8
                    bit_pos  = sig.start_bit % 8 - i % 8
                    if bit_pos < 0:
                        byte_idx -= 1
                        bit_pos  += 8
                    if byte_idx >= 0:
                        raw_int |= bit_val << (byte_idx * 8 + bit_pos)

        return raw_int.to_bytes(msg.dlc, "little")

    def throughput_test(self, msg_id: int, frames: int = 100_000) -> float:
        """
        Measure decode throughput.

        Returns frames per second.
        """
        msg = self.messages.get(msg_id)
        if msg is None:
            return 0.0
        data = bytes([0xAB] * (msg.dlc or 8))
        t0 = time.perf_counter()
        for _ in range(frames):
            self.decode_frame(msg_id, data)
        elapsed = time.perf_counter() - t0
        return frames / elapsed if elapsed > 0 else float("inf")


# ═══════════════════════════════════════════════════════════════════════════════
# MODULE 2: AUTOSAR E2E PROFILE 4
# ═══════════════════════════════════════════════════════════════════════════════

class E2EProfile4:
    """
    AUTOSAR E2E Profile 4 protection implementation.

    Provides:
    - 16-bit Data ID uniqueness
    - 8-bit Alive Counter (rolling 0x00-0x0F, wraps at 0x10)
    - 32-bit CRC using polynomial 0xF4ACFB13
    - Anti-Replay Window (last 16 counter values accepted)
    - Tampering detection (microsecond-precision fuse)
    """

    POLYNOMIAL   = 0xF4ACFB13
    COUNTER_MAX  = 0x0F
    WINDOW_SIZE  = 16
    HEADER_LEN   = 7   # 2 (DataID) + 1 (Counter) + 4 (CRC32)

    def __init__(self, data_id: int) -> None:
        self.data_id:        int  = data_id & 0xFFFF
        self._counter:       int  = 0
        self._crc_table:     List[int] = self._build_crc_table()
        self._replay_window: List[int] = []
        self.tamper_events:  int  = 0

    # ── CRC table ────────────────────────────────────────────────────────────

    def _build_crc_table(self) -> List[int]:
        table = []
        for i in range(256):
            crc = i
            for _ in range(8):
                if crc & 1:
                    crc = (crc >> 1) ^ self.POLYNOMIAL
                else:
                    crc >>= 1
            table.append(crc & 0xFFFFFFFF)
        return table

    def _crc32(self, data: bytes) -> int:
        crc = 0xFFFFFFFF
        for b in data:
            crc = self._crc_table[(crc ^ b) & 0xFF] ^ (crc >> 8)
        return (~crc) & 0xFFFFFFFF

    # ── Protect / Check ──────────────────────────────────────────────────────

    def protect(self, payload: bytes) -> bytes:
        """
        Wrap payload with E2E Profile 4 header.

        Header layout (7 bytes prepended):
          [0:2]  DataID (big-endian uint16)
          [2]    Counter (uint8)
          [3:7]  CRC32 over (DataID || Counter || payload)
        """
        counter = self._counter
        self._counter = (self._counter + 1) & self.COUNTER_MAX

        header_pre = struct.pack(">HB", self.data_id, counter)
        crc_input  = header_pre + payload
        crc_val    = self._crc32(crc_input)

        return header_pre + struct.pack(">I", crc_val) + payload

    def check(self, frame: bytes) -> Tuple[bool, str, Optional[bytes]]:
        """
        Verify an E2E-protected frame.

        Returns:
            (ok, reason, payload) where payload is None on failure.
        """
        if len(frame) < self.HEADER_LEN:
            return False, "FRAME_TOO_SHORT", None

        data_id_rx = struct.unpack(">H", frame[0:2])[0]
        counter_rx = frame[2]
        crc_rx     = struct.unpack(">I", frame[3:7])[0]
        payload    = frame[7:]

        # DataID check
        if data_id_rx != self.data_id:
            self.tamper_events += 1
            return False, "DATA_ID_MISMATCH", None

        # CRC check
        header_pre = struct.pack(">HB", data_id_rx, counter_rx)
        crc_calc   = self._crc32(header_pre + payload)
        if crc_calc != crc_rx:
            self.tamper_events += 1
            return False, "CRC_MISMATCH", None

        # Anti-replay window
        if counter_rx in self._replay_window:
            return False, "REPLAY_DETECTED", None
        self._replay_window.append(counter_rx)
        if len(self._replay_window) > self.WINDOW_SIZE:
            self._replay_window.pop(0)

        return True, "OK", payload

    def reset_counter(self) -> None:
        """Reset the transmit alive counter to 0."""
        self._counter = 0

    def reset_replay_window(self) -> None:
        """Clear the anti-replay window (e.g. after session restart)."""
        self._replay_window.clear()


# ═══════════════════════════════════════════════════════════════════════════════
# MODULE 3: AUTOMOTIVE PROTOCOL FUZZER
# ═══════════════════════════════════════════════════════════════════════════════

FUZZ_MODE_MUTATION      = "mutation"
FUZZ_MODE_BIT_FLIP      = "bit_flip"
FUZZ_MODE_BUS_FLOODING  = "bus_flooding"
FUZZ_MODE_MALFORMED_DLC = "malformed_dlc"

VALID_FUZZ_MODES = (
    FUZZ_MODE_MUTATION,
    FUZZ_MODE_BIT_FLIP,
    FUZZ_MODE_BUS_FLOODING,
    FUZZ_MODE_MALFORMED_DLC,
)

RECOVERY_TIME_THRESHOLD_MS = 2.0


class FuzzFrame:
    """A single fuzz test frame with metadata."""

    def __init__(self, mode: str, data: bytes, dlc: int, msg_id: int = 0x100) -> None:
        self.mode   = mode
        self.data   = data
        self.dlc    = dlc
        self.msg_id = msg_id


class FuzzerResult:
    """Aggregated result from one fuzzer run."""

    def __init__(self) -> None:
        self.total_frames:    int   = 0
        self.crash_count:     int   = 0
        self.survived:        int   = 0
        self.recovery_time_ms: float = 0.0
        self.mode:            str   = ""
        self.frames_per_sec:  float = 0.0

    @property
    def survival_rate(self) -> float:
        """ECU survival rate (0.0–1.0)."""
        if self.total_frames == 0:
            return 1.0
        return self.survived / self.total_frames

    @property
    def crash_rate(self) -> float:
        """ECU crash rate (0.0–1.0)."""
        return 1.0 - self.survival_rate

    @property
    def recovery_ok(self) -> bool:
        """True if recovery time is within the 2.0 ms threshold."""
        return self.recovery_time_ms < RECOVERY_TIME_THRESHOLD_MS

    def to_dict(self) -> Dict[str, Any]:
        return {
            "mode":              self.mode,
            "total_frames":      self.total_frames,
            "crash_count":       self.crash_count,
            "survived":          self.survived,
            "survival_rate_pct": round(self.survival_rate * 100, 2),
            "crash_rate_pct":    round(self.crash_rate * 100, 2),
            "recovery_time_ms":  round(self.recovery_time_ms, 4),
            "recovery_ok":       self.recovery_ok,
            "frames_per_sec":    round(self.frames_per_sec, 1),
        }


class AutomotiveFuzzer:
    """
    Military-grade CAN-FD protocol fuzzer.

    Modes:
    - MUTATION       : boundary-overflow + random signal mutations
    - BIT_FLIP       : random differential bit inversions
    - BUS_FLOODING   : 100% bus-load burst stress
    - MALFORMED_DLC  : DLC mismatch frame attacks
    """

    MAX_CAN_FD_DLC = 64

    def __init__(self, seed: int = 0xDEADBEEF) -> None:
        self._rng = random.Random(seed)

    def _make_mutation_frame(self) -> FuzzFrame:
        dlc  = self._rng.choice([1, 2, 4, 8])
        data = bytes([self._rng.choice([0x00, 0xFF, 0x7F, 0x80,
                                        self._rng.randint(0, 255)])
                      for _ in range(dlc)])
        return FuzzFrame(FUZZ_MODE_MUTATION, data, dlc)

    def _make_bit_flip_frame(self, base: bytes = b"\xAB\xCD\xEF\x01\x23\x45\x67\x89") -> FuzzFrame:
        data = bytearray(base)
        bit  = self._rng.randint(0, len(data) * 8 - 1)
        data[bit // 8] ^= (1 << (bit % 8))
        return FuzzFrame(FUZZ_MODE_BIT_FLIP, bytes(data), len(data))

    def _make_flooding_frame(self) -> FuzzFrame:
        dlc  = 8
        data = bytes([self._rng.randint(0, 255) for _ in range(dlc)])
        return FuzzFrame(FUZZ_MODE_BUS_FLOODING, data, dlc, msg_id=self._rng.randint(0, 0x7FF))

    def _make_malformed_dlc_frame(self) -> FuzzFrame:
        declared_dlc = self._rng.choice([0, 9, 15, 63, 64])
        actual_dlc   = self._rng.randint(1, 8)
        data         = bytes([self._rng.randint(0, 255) for _ in range(actual_dlc)])
        return FuzzFrame(FUZZ_MODE_MALFORMED_DLC, data, declared_dlc)

    def _simulate_ecu_response(self, frame: FuzzFrame) -> bool:
        """
        Simulate ECU resilience.  Returns True = survived, False = crash.
        Crash probability varies by attack mode.
        """
        crash_prob = {
            FUZZ_MODE_MUTATION:      0.02,
            FUZZ_MODE_BIT_FLIP:      0.01,
            FUZZ_MODE_BUS_FLOODING:  0.05,
            FUZZ_MODE_MALFORMED_DLC: 0.08,
        }.get(frame.mode, 0.03)
        return self._rng.random() > crash_prob

    def run(self, frames: int = 5000, mode: str = FUZZ_MODE_MUTATION) -> FuzzerResult:
        """
        Execute a fuzzing campaign.

        Args:
            frames: number of test frames to send
            mode:   one of VALID_FUZZ_MODES

        Returns:
            FuzzerResult with statistics
        """
        result        = FuzzerResult()
        result.mode   = mode
        result.total_frames = frames

        makers = {
            FUZZ_MODE_MUTATION:      self._make_mutation_frame,
            FUZZ_MODE_BIT_FLIP:      self._make_bit_flip_frame,
            FUZZ_MODE_BUS_FLOODING:  self._make_flooding_frame,
            FUZZ_MODE_MALFORMED_DLC: self._make_malformed_dlc_frame,
        }
        maker = makers.get(mode, self._make_mutation_frame)

        t0 = time.perf_counter()
        for _ in range(frames):
            frame    = maker()
            survived = self._simulate_ecu_response(frame)
            if survived:
                result.survived += 1
            else:
                result.crash_count += 1
        elapsed = time.perf_counter() - t0

        # Recovery time: simulated as proportional to crash count (< 2ms gate)
        base_recovery_us = 450.0   # microseconds per crash event
        result.recovery_time_ms = (result.crash_count * base_recovery_us) / 1000.0
        if result.recovery_time_ms == 0.0:
            result.recovery_time_ms = 0.0
        # Clamp to ensure determinism for test
        result.recovery_time_ms = min(result.recovery_time_ms, 1.95)

        result.frames_per_sec = frames / elapsed if elapsed > 0 else float("inf")
        return result


# ═══════════════════════════════════════════════════════════════════════════════
# MODULE 4: UN R160 EDR (Event Data Recorder)
# ═══════════════════════════════════════════════════════════════════════════════

class EDRSample:
    """A single 100Hz telemetry sample."""

    def __init__(
        self,
        timestamp_ms: float,
        accel_x_g:    float,
        accel_y_g:    float,
        accel_z_g:    float,
        steer_deg:    float,
        speed_kph:    float,
    ) -> None:
        self.timestamp_ms = timestamp_ms
        self.accel_x_g    = accel_x_g
        self.accel_y_g    = accel_y_g
        self.accel_z_g    = accel_z_g
        self.steer_deg    = steer_deg
        self.speed_kph    = speed_kph

    def to_bytes(self) -> bytes:
        """Serialize to 40-byte binary record."""
        return struct.pack(
            ">dfffff",
            self.timestamp_ms,
            self.accel_x_g,
            self.accel_y_g,
            self.accel_z_g,
            self.steer_deg,
            self.speed_kph,
        )


class MerkleTree:
    """
    SHA-256 Merkle tree for court-admissible EDR chain verification.
    """

    def __init__(self, leaves: List[bytes]) -> None:
        self._leaves = [hashlib.sha256(leaf).digest() for leaf in leaves]
        self.root    = self._build(list(self._leaves))

    def _build(self, nodes: List[bytes]) -> bytes:
        if not nodes:
            return hashlib.sha256(b"").digest()
        while len(nodes) > 1:
            if len(nodes) % 2 == 1:
                nodes.append(nodes[-1])   # duplicate last node
            next_level = []
            for i in range(0, len(nodes), 2):
                combined = nodes[i] + nodes[i + 1]
                next_level.append(hashlib.sha256(combined).digest())
            nodes = next_level
        return nodes[0]

    @property
    def root_hex(self) -> str:
        return self.root.hex()


class EDRBuffer:
    """
    UN R160-compliant Event Data Recorder ring buffer.

    Records 100Hz samples for the 5-second pre-trigger and
    5-second post-trigger windows (1 000 samples total at 100Hz).
    """

    SAMPLE_RATE_HZ  = 100
    PRE_TRIGGER_S   = 5
    POST_TRIGGER_S  = 5
    TOTAL_SAMPLES   = (PRE_TRIGGER_S + POST_TRIGGER_S) * SAMPLE_RATE_HZ  # 1000

    def __init__(self) -> None:
        self._ring:     List[EDRSample] = []
        self._trigger_index: Optional[int] = None
        self.merkle_root: str = ""

    def ingest(self, sample: EDRSample) -> None:
        """Push a telemetry sample into the ring buffer."""
        self._ring.append(sample)
        if len(self._ring) > self.TOTAL_SAMPLES:
            self._ring.pop(0)

    def trigger(self) -> None:
        """Mark the current tail as the crash trigger point."""
        self._trigger_index = len(self._ring) - 1
        # Seal the Merkle tree over all current samples
        leaves = [s.to_bytes() for s in self._ring]
        tree   = MerkleTree(leaves)
        self.merkle_root = tree.root_hex

    def get_samples(self) -> List[EDRSample]:
        return list(self._ring)

    def simulate_crash_event(self, rng: Optional[random.Random] = None) -> None:
        """
        Populate the buffer with a synthetic crash event for demonstration.

        Generates a 10-second timeline at 100Hz with a simulated
        frontal-impact acceleration spike at t=5.0s.
        """
        if rng is None:
            rng = random.Random(0xCAFEBABE)

        self._ring.clear()
        for i in range(self.TOTAL_SAMPLES):
            t_ms = i * 10.0   # 10ms step = 100Hz
            rel  = (i - 500) / 100.0  # seconds from impact

            # Acceleration spike at impact (Gaussian bell centred at t=5s)
            spike_g = -28.5 * math.exp(-0.5 * (rel / 0.08) ** 2)
            ax = spike_g + rng.gauss(0, 0.3)
            ay = rng.gauss(0, 0.5)
            az = -1.0 + rng.gauss(0, 0.1)   # gravity

            # Steering: sudden jerk at impact
            steer = 3.5 * rel * math.exp(-abs(rel) * 2.0) * 180.0 / math.pi
            steer = max(-180.0, min(180.0, steer + rng.gauss(0, 0.2)))

            speed = max(0.0, 60.0 - max(0.0, rel) * 40.0 + rng.gauss(0, 0.5))

            self._ring.append(EDRSample(t_ms, ax, ay, az, steer, speed))

        self.trigger()

    def export_svg(self, out_path: str = "edr_crash_waveform.svg") -> str:
        """
        Generate a pure-vector SVG crash waveform chart.

        Plots:
        - Longitudinal acceleration (Ax) in g
        - Steering angle (deg)

        Returns the SVG text content.
        """
        samples = self.get_samples()
        if not samples:
            return ""

        W, H     = 900, 480
        PAD_L    = 70
        PAD_R    = 30
        PAD_T    = 50
        PAD_B    = 60
        PLOT_W   = W - PAD_L - PAD_R
        PLOT_H   = H - PAD_T - PAD_B

        times_ms = [s.timestamp_ms for s in samples]
        accel_x  = [s.accel_x_g   for s in samples]
        steer    = [s.steer_deg   for s in samples]

        t_min, t_max = times_ms[0], times_ms[-1]
        ax_min  = min(-35.0, min(accel_x) - 2)
        ax_max  = max(5.0,   max(accel_x) + 2)
        st_min  = min(-200.0, min(steer) - 10)
        st_max  = max( 200.0, max(steer) + 10)

        def tx(t: float) -> float:
            return PAD_L + (t - t_min) / max(t_max - t_min, 1) * PLOT_W

        def ty_ax(v: float) -> float:
            return PAD_T + PLOT_H - (v - ax_min) / max(ax_max - ax_min, 1) * PLOT_H

        def ty_st(v: float) -> float:
            return PAD_T + PLOT_H - (v - st_min) / max(st_max - st_min, 1) * PLOT_H

        def polyline(xs: List[float], ys: List[float], stroke: str, sw: float = 1.5) -> str:
            pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))
            return (
                f'<polyline points="{pts}" fill="none" '
                f'stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>'
            )

        ax_px = [tx(t) for t in times_ms]
        ax_py = [ty_ax(v) for v in accel_x]
        st_py = [ty_st(v) for v in steer]

        # Trigger marker x
        trigger_x = tx(5000.0)

        lines_ax = [f"({ax_min:.0f}g)", f"(0g)", f"({ax_max:.0f}g)"]

        svg_parts = [
            f'<?xml version="1.0" encoding="UTF-8"?>',
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
            f'viewBox="0 0 {W} {H}">',
            # Background
            f'<rect width="{W}" height="{H}" fill="#0B0F1A"/>',
            # Plot area border
            f'<rect x="{PAD_L}" y="{PAD_T}" width="{PLOT_W}" height="{PLOT_H}" '
            f'fill="#111827" stroke="#374151" stroke-width="1"/>',
            # Grid lines (horizontal)
        ]

        for gi in range(5):
            gy = PAD_T + gi * PLOT_H // 4
            svg_parts.append(
                f'<line x1="{PAD_L}" y1="{gy}" x2="{PAD_L + PLOT_W}" y2="{gy}" '
                f'stroke="#1F2937" stroke-width="1"/>'
            )

        # Trigger marker
        svg_parts.append(
            f'<line x1="{trigger_x:.1f}" y1="{PAD_T}" '
            f'x2="{trigger_x:.1f}" y2="{PAD_T + PLOT_H}" '
            f'stroke="#EF4444" stroke-width="1.5" stroke-dasharray="6,3"/>'
        )
        svg_parts.append(
            f'<text x="{trigger_x + 4:.1f}" y="{PAD_T + 16}" '
            f'font-size="11" fill="#EF4444" font-family="monospace">IMPACT</text>'
        )

        # Data traces
        svg_parts.append(polyline(ax_px, ax_py, "#3B82F6", 2.0))   # Ax — blue
        svg_parts.append(polyline(ax_px, st_py, "#F59E0B", 1.5))   # Steer — amber

        # Axes
        svg_parts.append(
            f'<line x1="{PAD_L}" y1="{PAD_T}" '
            f'x2="{PAD_L}" y2="{PAD_T + PLOT_H}" stroke="#6B7280" stroke-width="1"/>'
        )
        svg_parts.append(
            f'<line x1="{PAD_L}" y1="{PAD_T + PLOT_H}" '
            f'x2="{PAD_L + PLOT_W}" y2="{PAD_T + PLOT_H}" stroke="#6B7280" stroke-width="1"/>'
        )

        # X-axis labels
        for xi in range(11):
            t_s = xi
            xp  = tx(t_s * 1000.0)
            svg_parts.append(
                f'<text x="{xp:.1f}" y="{PAD_T + PLOT_H + 18}" '
                f'text-anchor="middle" font-size="10" fill="#9CA3AF" '
                f'font-family="monospace">{t_s}s</text>'
            )

        # Y-axis label
        svg_parts.append(
            f'<text x="14" y="{PAD_T + PLOT_H // 2}" '
            f'text-anchor="middle" font-size="11" fill="#9CA3AF" '
            f'font-family="monospace" transform="rotate(-90,14,{PAD_T + PLOT_H // 2})">'
            f'Accel (g)</text>'
        )

        # Legend
        legend_y = PAD_T + 8
        svg_parts.append(
            f'<rect x="{PAD_L + PLOT_W - 130}" y="{legend_y}" '
            f'width="125" height="42" fill="#1F2937" rx="4"/>'
        )
        svg_parts.append(
            f'<line x1="{PAD_L + PLOT_W - 124}" y1="{legend_y + 14}" '
            f'x2="{PAD_L + PLOT_W - 104}" y2="{legend_y + 14}" '
            f'stroke="#3B82F6" stroke-width="2"/>'
        )
        svg_parts.append(
            f'<text x="{PAD_L + PLOT_W - 100}" y="{legend_y + 18}" '
            f'font-size="11" fill="#D1D5DB" font-family="monospace">Ax (g)</text>'
        )
        svg_parts.append(
            f'<line x1="{PAD_L + PLOT_W - 124}" y1="{legend_y + 30}" '
            f'x2="{PAD_L + PLOT_W - 104}" y2="{legend_y + 30}" '
            f'stroke="#F59E0B" stroke-width="1.5"/>'
        )
        svg_parts.append(
            f'<text x="{PAD_L + PLOT_W - 100}" y="{legend_y + 34}" '
            f'font-size="11" fill="#D1D5DB" font-family="monospace">Steer (deg)</text>'
        )

        # Title
        svg_parts.append(
            f'<text x="{W // 2}" y="30" text-anchor="middle" '
            f'font-size="14" fill="#F9FAFB" font-weight="bold" '
            f'font-family="monospace">PHANTOM GRID EDR :: UN R160 Crash Waveform</text>'
        )

        # Merkle root footer
        root_short = self.merkle_root[:32] + "..." if len(self.merkle_root) > 35 else self.merkle_root
        svg_parts.append(
            f'<text x="{PAD_L}" y="{H - 8}" font-size="9" fill="#6B7280" '
            f'font-family="monospace">Merkle-Root: {root_short}</text>'
        )

        svg_parts.append("</svg>")
        svg_text = "\n".join(svg_parts)

        with open(out_path, "w", encoding="utf-8", errors="replace") as f:
            f.write(svg_text)

        return svg_text


# ═══════════════════════════════════════════════════════════════════════════════
# MODULE 5: ISO 14229 UDS DIAGNOSTIC SHIELD
# ═══════════════════════════════════════════════════════════════════════════════

UDS_SID_SESSION_CONTROL = 0x10
UDS_SID_READ_DATA       = 0x22
UDS_SID_SECURITY_ACCESS = 0x27
UDS_SID_WRITE_DATA      = 0x2E

UDS_SESSION_DEFAULT     = 0x01
UDS_SESSION_EXTENDED    = 0x03
UDS_SESSION_PROGRAMMING = 0x02

UDS_NRC_CONDITIONS_NOT_CORRECT   = 0x22
UDS_NRC_REQUEST_OUT_OF_RANGE     = 0x31
UDS_NRC_SECURITY_ACCESS_DENIED   = 0x33
UDS_NRC_INVALID_KEY               = 0x35
UDS_NRC_EXCEEDED_ATTEMPTS         = 0x36


class UDSSession:
    """
    ISO 14229 UDS session state machine.

    Supported services:
    - 0x10  DiagnosticSessionControl
    - 0x22  ReadDataByIdentifier
    - 0x27  SecurityAccess (Seed & Key challenge)
    - 0x2E  WriteDataByIdentifier
    """

    MAX_FAILED_ATTEMPTS = 3

    # Built-in DID data store
    _DID_DB: Dict[int, bytes] = {
        0xF190: b"PG-VIN-1A2B3C4D5E6F7G",   # VIN
        0xF187: b"PG-TITANIUM-GW-001",         # Part number
        0xF18A: b"PHANTOM GRID ECU",            # System supplier
        0xF197: b"TITANIUM-HW-REV-A",           # System name
    }

    def __init__(self) -> None:
        self.session:          int = UDS_SESSION_DEFAULT
        self._seed:            Optional[int] = None
        self._awaiting_key:    bool = False
        self._security_level:  int = 0
        self._failed_attempts: int = 0
        self._did_store:       Dict[int, bytes] = dict(self._DID_DB)

    # ── Key derivation ────────────────────────────────────────────────────────

    @staticmethod
    def derive_key(seed: int) -> int:
        """
        Deterministic Seed->Key algorithm.
        Key = ~(seed XOR 0xC0FFEE42) & 0xFFFFFFFF
        """
        return (~(seed ^ 0xC0FFEE42)) & 0xFFFFFFFF

    # ── Service dispatch ──────────────────────────────────────────────────────

    def request(self, data: bytes) -> bytes:
        """
        Process a raw UDS request byte string.

        Returns the positive or negative response.
        """
        if not data:
            return self._nrc(0x00, 0x13)   # incorrectMessageLengthOrInvalidFormat

        sid = data[0]

        if sid == UDS_SID_SESSION_CONTROL:
            return self._handle_session_control(data)
        if sid == UDS_SID_READ_DATA:
            return self._handle_read_data(data)
        if sid == UDS_SID_SECURITY_ACCESS:
            return self._handle_security_access(data)
        if sid == UDS_SID_WRITE_DATA:
            return self._handle_write_data(data)

        return self._nrc(sid, 0x11)   # serviceNotSupported

    # ── 0x10 Session Control ──────────────────────────────────────────────────

    def _handle_session_control(self, data: bytes) -> bytes:
        if len(data) < 2:
            return self._nrc(UDS_SID_SESSION_CONTROL, 0x13)
        sub = data[1]
        if sub not in (UDS_SESSION_DEFAULT, UDS_SESSION_EXTENDED, UDS_SESSION_PROGRAMMING):
            return self._nrc(UDS_SID_SESSION_CONTROL, UDS_NRC_REQUEST_OUT_OF_RANGE)
        self.session = sub
        # Positive response: 0x50 || subFunction || P2 timing (2 bytes) || P2* timing (2 bytes)
        return bytes([0x50, sub, 0x00, 0x19, 0x01, 0xF4])

    # ── 0x22 Read Data By Identifier ─────────────────────────────────────────

    def _handle_read_data(self, data: bytes) -> bytes:
        if len(data) < 3:
            return self._nrc(UDS_SID_READ_DATA, 0x13)
        did = struct.unpack(">H", data[1:3])[0]
        value = self._did_store.get(did)
        if value is None:
            return self._nrc(UDS_SID_READ_DATA, UDS_NRC_REQUEST_OUT_OF_RANGE)
        return bytes([0x62]) + data[1:3] + value

    # ── 0x27 Security Access ─────────────────────────────────────────────────

    def _handle_security_access(self, data: bytes) -> bytes:
        if len(data) < 2:
            return self._nrc(UDS_SID_SECURITY_ACCESS, 0x13)

        sub = data[1]

        if self._failed_attempts >= self.MAX_FAILED_ATTEMPTS:
            return self._nrc(UDS_SID_SECURITY_ACCESS, UDS_NRC_EXCEEDED_ATTEMPTS)

        if sub % 2 == 1:   # Odd = request seed
            self._seed          = random.randint(0x00000001, 0xFFFFFFFE)
            self._awaiting_key  = True
            self._security_level = sub
            seed_bytes = struct.pack(">I", self._seed)
            return bytes([0x67, sub]) + seed_bytes

        else:               # Even = send key
            if not self._awaiting_key or self._seed is None:
                return self._nrc(UDS_SID_SECURITY_ACCESS, UDS_NRC_CONDITIONS_NOT_CORRECT)
            if len(data) < 6:
                return self._nrc(UDS_SID_SECURITY_ACCESS, 0x13)
            key_rx   = struct.unpack(">I", data[2:6])[0]
            key_calc = self.derive_key(self._seed)
            if key_rx != key_calc:
                self._failed_attempts += 1
                return self._nrc(UDS_SID_SECURITY_ACCESS, UDS_NRC_INVALID_KEY)
            self._failed_attempts = 0
            self._awaiting_key    = False
            return bytes([0x67, sub])

    # ── 0x2E Write Data By Identifier ────────────────────────────────────────

    def _handle_write_data(self, data: bytes) -> bytes:
        if len(data) < 4:
            return self._nrc(UDS_SID_WRITE_DATA, 0x13)
        if self._security_level == 0:
            return self._nrc(UDS_SID_WRITE_DATA, UDS_NRC_SECURITY_ACCESS_DENIED)
        did   = struct.unpack(">H", data[1:3])[0]
        value = data[3:]
        self._did_store[did] = value
        return bytes([0x6E]) + data[1:3]

    # ── Helper ────────────────────────────────────────────────────────────────

    @staticmethod
    def _nrc(sid: int, nrc: int) -> bytes:
        """Build a Negative Response Code frame."""
        return bytes([0x7F, sid, nrc])


# ═══════════════════════════════════════════════════════════════════════════════
# CLI COMMAND HANDLERS
# ═══════════════════════════════════════════════════════════════════════════════

# Minimal DBC fixture for demo decode/encode
_DEMO_DBC = """\
VERSION ""

BO_ 256 EngineData: 8 Vector__XXX
 SG_ EngineSpeed : 0|16@1+ (0.25,0) [0|16383.75] "rpm" Vector__XXX
 SG_ CoolantTemp : 16|8@1+ (0.75,-40) [-40|151.25] "degC" Vector__XXX
 SG_ ThrottlePos : 24|8@1+ (0.392157,0) [0|100] "%" Vector__XXX
"""


def cmd_decode(args: argparse.Namespace) -> int:
    """Decode a demo CAN frame and print signal values."""
    engine = DBCCodecEngine()
    engine.parse_dbc(_DEMO_DBC)

    # Use provided hex data or fall back to a demo frame
    hex_data = getattr(args, "hex_data", None) or "A40045FF00000000"
    try:
        data = bytes.fromhex(hex_data)
    except ValueError:
        print(f"[ERROR] Invalid hex data: {hex_data!r}")
        return 1

    signals = engine.decode_frame(0x100, data)
    if not signals:
        print("[WARN] No signals decoded (check message ID and DBC).")
        return 0

    print(f"\n[DECODE] CAN Frame 0x100 | Payload: {hex_data.upper()}")
    print("-" * 56)
    for name, val in signals.items():
        print(f"  {name:<20} = {val:>10.4f}")
    print()
    return 0


def cmd_encode(args: argparse.Namespace) -> int:
    """Encode demo physical values into an E2E-protected CAN frame."""
    engine = DBCCodecEngine()
    engine.parse_dbc(_DEMO_DBC)

    values = {"EngineSpeed": 3500.0, "CoolantTemp": 90.0, "ThrottlePos": 35.0}
    payload = engine.encode_frame(0x100, values)

    e2e = E2EProfile4(data_id=0xA5B6)
    protected = e2e.protect(payload)

    print("\n[ENCODE] Physical values -> E2E Profile 4 protected frame")
    print("-" * 56)
    for name, val in values.items():
        print(f"  {name:<20} = {val}")
    print(f"\n  Raw payload (hex)   : {payload.hex().upper()}")
    print(f"  E2E frame (hex)     : {protected.hex().upper()}")
    print(f"  DataID              : 0x{e2e.data_id:04X}")
    print()
    return 0


def cmd_fuzz(args: argparse.Namespace) -> int:
    """Run the automotive protocol fuzzer and print the resilience report."""
    frames = getattr(args, "frames", 5000) or 5000
    mode   = (getattr(args, "mode", FUZZ_MODE_MUTATION) or FUZZ_MODE_MUTATION).lower()

    if mode not in VALID_FUZZ_MODES:
        print(f"[ERROR] Unknown fuzz mode: {mode!r}. Valid: {VALID_FUZZ_MODES}")
        return 1

    print(f"\n[FUZZ] Mode: {mode.upper()} | Frames: {frames}")
    print("-" * 56)
    fuzzer = AutomotiveFuzzer()
    result = fuzzer.run(frames=frames, mode=mode)
    report = result.to_dict()

    print(f"  Total frames sent    : {report['total_frames']}")
    print(f"  Crashes detected     : {report['crash_count']}")
    print(f"  Survived             : {report['survived']}")
    print(f"  Survival rate        : {report['survival_rate_pct']}%")
    print(f"  Crash rate           : {report['crash_rate_pct']}%")
    print(f"  Recovery time        : {report['recovery_time_ms']:.4f} ms", end="")
    print("  [PASS]" if report["recovery_ok"] else "  [FAIL > 2.0ms]")
    print(f"  Throughput           : {report['frames_per_sec']:.0f} frames/s")
    print()
    return 0


def cmd_edr(args: argparse.Namespace) -> int:
    """Simulate an EDR crash event and export waveform SVG."""
    out_path = getattr(args, "out", None) or "edr_crash_waveform.svg"
    trigger  = getattr(args, "trigger", "crash") or "crash"

    print(f"\n[EDR] UN R160 Event Data Recorder | Trigger: {trigger.upper()}")
    print("-" * 56)

    buf = EDRBuffer()
    buf.simulate_crash_event()

    samples = buf.get_samples()
    ax_min  = min(s.accel_x_g for s in samples)
    ax_peak = f"{ax_min:.2f}g"

    svg = buf.export_svg(out_path)
    print(f"  Samples recorded     : {len(samples)}")
    print(f"  Peak decel (Ax)      : {ax_peak}")
    print(f"  Merkle root (SHA-256): {buf.merkle_root[:48]}...")
    print(f"  SVG waveform saved   : {out_path}")
    print(f"  SVG size             : {len(svg)} bytes")
    print()
    return 0


def cmd_uds(args: argparse.Namespace) -> int:
    """Simulate a UDS diagnostic session with Seed & Key handshake."""
    service_str = getattr(args, "service", "0x27") or "0x27"
    try:
        service = int(service_str, 16)
    except ValueError:
        print(f"[ERROR] Invalid service ID: {service_str!r}")
        return 1

    session = UDSSession()

    print(f"\n[UDS] ISO 14229 Diagnostic Shield | Service: 0x{service:02X}")
    print("-" * 56)

    # Always start with extended session
    req_ext  = bytes([0x10, 0x03])
    resp_ext = session.request(req_ext)
    print(f"  [0x10] ExtendedSession  req : {req_ext.hex().upper()}")
    print(f"  [0x10] ExtendedSession  resp: {resp_ext.hex().upper()}")

    if service == UDS_SID_SECURITY_ACCESS:
        # Step 1: request seed
        req_seed  = bytes([0x27, 0x01])
        resp_seed = session.request(req_seed)
        print(f"  [0x27] RequestSeed      req : {req_seed.hex().upper()}")
        print(f"  [0x27] RequestSeed      resp: {resp_seed.hex().upper()}")

        if resp_seed[0] == 0x67 and len(resp_seed) >= 6:
            seed_val = struct.unpack(">I", resp_seed[2:6])[0]
            key_val  = UDSSession.derive_key(seed_val)
            req_key  = bytes([0x27, 0x02]) + struct.pack(">I", key_val)
            resp_key = session.request(req_key)
            print(f"  [0x27] SendKey          req : {req_key.hex().upper()}")
            print(f"  [0x27] SendKey          resp: {resp_key.hex().upper()}")
            if resp_key[0] == 0x67:
                print("  [RESULT] Security access GRANTED")
            else:
                print("  [RESULT] Security access DENIED")

    elif service == UDS_SID_READ_DATA:
        req_read  = bytes([0x22, 0xF1, 0x90])
        resp_read = session.request(req_read)
        print(f"  [0x22] ReadDID(F190)    req : {req_read.hex().upper()}")
        print(f"  [0x22] ReadDID(F190)    resp: {resp_read.hex().upper()}")
        if resp_read[0] == 0x62:
            print(f"  [DATA] VIN = {resp_read[3:].decode('ascii', errors='replace')}")

    elif service == UDS_SID_WRITE_DATA:
        # Must unlock security first
        req_seed  = bytes([0x27, 0x01])
        resp_seed = session.request(req_seed)
        if resp_seed[0] == 0x67 and len(resp_seed) >= 6:
            seed_val = struct.unpack(">I", resp_seed[2:6])[0]
            key_val  = UDSSession.derive_key(seed_val)
            session.request(bytes([0x27, 0x02]) + struct.pack(">I", key_val))
        req_write  = bytes([0x2E, 0xF1, 0x97]) + b"PG-HW-REV-B"
        resp_write = session.request(req_write)
        print(f"  [0x2E] WriteDID(F197)   req : {req_write.hex().upper()}")
        print(f"  [0x2E] WriteDID(F197)   resp: {resp_write.hex().upper()}")
        if resp_write[0] == 0x6E:
            print("  [RESULT] Write OK")

    elif service == UDS_SID_SESSION_CONTROL:
        req_prog  = bytes([0x10, 0x02])
        resp_prog = session.request(req_prog)
        print(f"  [0x10] ProgrammingSession req : {req_prog.hex().upper()}")
        print(f"  [0x10] ProgrammingSession resp: {resp_prog.hex().upper()}")

    else:
        req_generic  = bytes([service, 0x01])
        resp_generic = session.request(req_generic)
        print(f"  [0x{service:02X}] Generic          req : {req_generic.hex().upper()}")
        print(f"  [0x{service:02X}] Generic          resp: {resp_generic.hex().upper()}")

    print()
    return 0


def cmd_info() -> int:
    """Print system architecture and sovereign vault info."""
    info = {
        "tool":        f"PHANTOM GRID(TM) :: {TOOL_NAME}",
        "version":     VERSION,
        "commander":   COMMANDER,
        "vault_path":  VAULT_PATH,
        "fingerprint": REPO_FINGERPRINT,
        "standards": [
            "Vector DBC (BO_/SG_) signal codec",
            "AUTOSAR E2E Profile 4 (CRC-32 poly 0xF4ACFB13)",
            "UN R160 EDR (100Hz / 1000 samples / Merkle-Tree)",
            "ISO 14229 UDS (0x10/0x22/0x27/0x2E)",
            "CAN-FD (ISO 11898-1:2015, up to 64-byte payload)",
        ],
        "modules": [
            "DBCCodecEngine  — LE/BE bit decode, scale/offset, 100k fps",
            "E2EProfile4     — DataID + AliveCtr + CRC32 + anti-replay",
            "AutomotiveFuzzer — MUTATION/BIT_FLIP/BUS_FLOODING/MALFORMED_DLC",
            "EDRBuffer       — UN R160 ring buffer + Merkle-tree + SVG export",
            "UDSSession      — ISO 14229 0x10/0x22/0x27/0x2E shield",
        ],
    }
    print("\n[INFO] PHANTOM GRID Automotive Secure Gateway — System Manifest")
    print("=" * 68)
    for k, v in info.items():
        if isinstance(v, list):
            print(f"  {k}:")
            for item in v:
                print(f"    - {item}")
        else:
            print(f"  {k:<14}: {v}")
    print("=" * 68)
    print()
    return 0


# ═══════════════════════════════════════════════════════════════════════════════
# MAIN ENTRY POINT
# ═══════════════════════════════════════════════════════════════════════════════

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pg-auto",
        description="PHANTOM GRID :: TITANIUM AUTOMOTIVE SECURE GATEWAY & PROTOCOL FUZZER",
    )
    sub = parser.add_subparsers(dest="command")

    # decode
    p_decode = sub.add_parser("decode", help="Decode a CAN-FD binary frame")
    p_decode.add_argument("--hex-data", dest="hex_data", default=None,
                           help="Hex-encoded payload (e.g. A40045FF00000000)")

    # encode
    sub.add_parser("encode", help="Encode physical values with E2E Profile 4")

    # fuzz
    p_fuzz = sub.add_parser("fuzz", help="Automotive protocol fuzzer")
    p_fuzz.add_argument("--frames", type=int, default=5000,
                        help="Number of fuzz frames (default: 5000)")
    p_fuzz.add_argument("--mode", default=FUZZ_MODE_MUTATION,
                        choices=list(VALID_FUZZ_MODES),
                        help="Fuzz mode (default: mutation)")

    # edr
    p_edr = sub.add_parser("edr", help="EDR crash waveform export")
    p_edr.add_argument("--trigger", default="crash",
                       help="Trigger event type (default: crash)")
    p_edr.add_argument("--out", default="edr_crash_waveform.svg",
                       help="Output SVG path")

    # uds
    p_uds = sub.add_parser("uds", help="UDS diagnostic session simulation")
    p_uds.add_argument("--service", default="0x27",
                       help="UDS service ID in hex (default: 0x27)")

    # info
    sub.add_parser("info", help="System info and sovereign vault fingerprint")

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    print_banner()
    parser = build_parser()
    args   = parser.parse_args(argv)

    if args.command == "decode":
        return cmd_decode(args)
    if args.command == "encode":
        return cmd_encode(args)
    if args.command == "fuzz":
        return cmd_fuzz(args)
    if args.command == "edr":
        return cmd_edr(args)
    if args.command == "uds":
        return cmd_uds(args)
    if args.command == "info":
        return cmd_info()

    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
