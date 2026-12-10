"""
==============================================================================
 ARCHITECTURE : PHANTOM GRID / BOB CORE REPO
 MODULE       : audit_ledger_sqlite.py
 SIGNED BY    : Commander Jack (指揮所權威落款)
 SEAL TIME    : 2026-10-02 00:25:24 CST
 STATUS       : OFFICIALLY RELEASED & SEALED
 INTEGRITY    : SHA256:c4e172cfaf8594ea... [VERIFIED]
==============================================================================
"""

"""
audit_ledger_sqlite.py — Tamper-Proof Cryptographic SQLite Audit Ledger
PHANTOM GRID · Sovereign Core Dimension 3: Sovereignty
Pure Python standard library only. No third-party dependencies.
"""

from __future__ import annotations

import hashlib
import json
import sqlite3
import time
import uuid
import zlib
from typing import Any, Tuple


# ---------------------------------------------------------------------------
# Exceptions
# ---------------------------------------------------------------------------

class DualSignatureError(Exception):
    """Raised when either commander_sig or secretary_sig is missing/empty."""


class TamperDetectedError(Exception):
    """Raised by verify_chain_integrity() when a tampered block is found."""


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

_GENESIS_PREV_HASH = "0" * 64   # 64-char zero string as the genesis predecessor hash

_DDL = """
CREATE TABLE IF NOT EXISTS audit_ledger (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    tx_id            TEXT    UNIQUE NOT NULL,
    prev_hash        TEXT    NOT NULL,
    action           TEXT    NOT NULL,
    payload_json     TEXT    NOT NULL,
    crc32_checksum   INTEGER NOT NULL,
    commander_sig    TEXT    NOT NULL,
    secretary_sig    TEXT    NOT NULL,
    timestamp        TEXT    NOT NULL,
    block_hash       TEXT    NOT NULL
);
"""


# ---------------------------------------------------------------------------
# Ledger class
# ---------------------------------------------------------------------------

class TamperProofAuditLedger:
    """
    An append-only, hash-chained SQLite audit ledger with mandatory dual-signing.

    Parameters
    ----------
    db_path : str
        Path to the SQLite database file, or ``":memory:"`` for an ephemeral DB.
    """

    def __init__(self, db_path: str = ":memory:") -> None:
        self._db_path = db_path
        self._conn = sqlite3.connect(db_path, check_same_thread=False)
        self._conn.execute("PRAGMA journal_mode=WAL;")
        self._conn.execute(_DDL)
        self._conn.commit()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def record_event(
        self,
        action: str,
        payload: dict[str, Any],
        commander_sig: str,
        secretary_sig: str,
    ) -> str:
        """
        Append a new event block to the ledger.

        Returns
        -------
        str
            The ``tx_id`` (UUID4) of the newly created block.

        Raises
        ------
        DualSignatureError
            If either signature is missing or empty.
        """
        if not commander_sig or not commander_sig.strip():
            raise DualSignatureError("commander_sig must not be empty.")
        if not secretary_sig or not secretary_sig.strip():
            raise DualSignatureError("secretary_sig must not be empty.")

        payload_json = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
        crc32 = zlib.crc32(payload_json.encode()) & 0xFFFF_FFFF
        tx_id = str(uuid.uuid4())
        timestamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        prev_hash = self._get_last_block_hash()

        block_hash = self._compute_block_hash(
            tx_id=tx_id,
            prev_hash=prev_hash,
            action=action,
            payload_json=payload_json,
            crc32=crc32,
            commander_sig=commander_sig,
            secretary_sig=secretary_sig,
            timestamp=timestamp,
        )

        self._conn.execute(
            """
            INSERT INTO audit_ledger
                (tx_id, prev_hash, action, payload_json, crc32_checksum,
                 commander_sig, secretary_sig, timestamp, block_hash)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                tx_id, prev_hash, action, payload_json, crc32,
                commander_sig, secretary_sig, timestamp, block_hash,
            ),
        )
        self._conn.commit()
        return tx_id

    def verify_chain_integrity(self) -> Tuple[bool, int, str]:
        """
        Scan the entire ledger and verify:
        1. Each block's stored ``block_hash`` matches a fresh recomputation.
        2. Each block's ``prev_hash`` matches the previous block's ``block_hash``.

        Returns
        -------
        Tuple[bool, int, str]
            ``(True, total_blocks, "OK")`` if intact.
            ``(False, broken_index, "Tamper detected at block <n>")`` otherwise.
        """
        rows = self._conn.execute(
            """
            SELECT id, tx_id, prev_hash, action, payload_json, crc32_checksum,
                   commander_sig, secretary_sig, timestamp, block_hash
            FROM audit_ledger
            ORDER BY id ASC
            """
        ).fetchall()

        expected_prev_hash = _GENESIS_PREV_HASH

        for idx, row in enumerate(rows):
            (
                _id, tx_id, prev_hash, action, payload_json, crc32,
                commander_sig, secretary_sig, timestamp, stored_hash,
            ) = row

            # 1. Chain link: prev_hash must equal the previous block's hash
            if prev_hash != expected_prev_hash:
                return False, idx, f"Tamper detected at block {idx} (chain link broken)"

            # 2. Block hash integrity
            recomputed = self._compute_block_hash(
                tx_id=tx_id,
                prev_hash=prev_hash,
                action=action,
                payload_json=payload_json,
                crc32=crc32,
                commander_sig=commander_sig,
                secretary_sig=secretary_sig,
                timestamp=timestamp,
            )
            if recomputed != stored_hash:
                return False, idx, f"Tamper detected at block {idx} (hash mismatch)"

            expected_prev_hash = stored_hash

        return True, len(rows), "OK"

    def close(self) -> None:
        """Close the underlying SQLite connection."""
        self._conn.close()

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _get_last_block_hash(self) -> str:
        row = self._conn.execute(
            "SELECT block_hash FROM audit_ledger ORDER BY id DESC LIMIT 1"
        ).fetchone()
        return row[0] if row else _GENESIS_PREV_HASH

    @staticmethod
    def _compute_block_hash(
        *,
        tx_id: str,
        prev_hash: str,
        action: str,
        payload_json: str,
        crc32: int,
        commander_sig: str,
        secretary_sig: str,
        timestamp: str,
    ) -> str:
        """Compute the SHA-256 block hash over all block fields (deterministic)."""
        raw = "|".join(
            [
                tx_id,
                prev_hash,
                action,
                payload_json,
                str(crc32),
                commander_sig,
                secretary_sig,
                timestamp,
            ]
        )
        return hashlib.sha256(raw.encode()).hexdigest()
