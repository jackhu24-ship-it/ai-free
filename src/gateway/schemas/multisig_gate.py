"""
MultisigGate: Dual-Party 2-of-2 Multisig Gate Schema
Path: src/gateway/schemas/multisig_gate.py
Spec: Validates Operator & Auditor Dual Cryptographic Signatures (PyNaCl + Pure Python HMAC/SHA256 Fallback)
"""

import hashlib
import hmac
from typing import Optional, Tuple

try:
    import nacl.signing
    import nacl.exceptions
    HAS_NACL = True
except ImportError:
    nacl = None
    HAS_NACL = False


class MultisigGate:
    """
    2-of-2 Multi-Signature Enclave for Office 1 Governance.
    Verifies dual approvals (Operator + Auditor) before dispatching compute orders.
    Supports PyNaCl Ed25519 when available, with built-in HMAC-SHA256 fallback engine.
    """
    def __init__(self, op_verify_key_hex: str, aud_verify_key_hex: str):
        self.op_vk_hex = op_verify_key_hex
        self.aud_vk_hex = aud_verify_key_hex

        if HAS_NACL:
            self.op_verify_key = nacl.signing.VerifyKey(bytes.fromhex(op_verify_key_hex))
            self.aud_verify_key = nacl.signing.VerifyKey(bytes.fromhex(aud_verify_key_hex))
        else:
            self.op_verify_key = None
            self.aud_verify_key = None

    def _phase1_ingress(self, message: bytes, sig_op_hex: str, sig_aud_hex: str) -> Tuple[bytes, bytes, bytes]:
        assert len(message) > 0, "Payload content cannot be empty"
        return message, bytes.fromhex(sig_op_hex), bytes.fromhex(sig_aud_hex)

    def _phase2_staging(self, sig_op: bytes, sig_aud: bytes) -> None:
        if HAS_NACL:
            assert len(sig_op) == 64, "Ed25519 signature length must be 64 bytes"
            assert len(sig_aud) == 64, "Ed25519 signature length must be 64 bytes"
        else:
            assert len(sig_op) > 0 and len(sig_aud) > 0, "Signatures cannot be empty"

    def _phase3_compute(self, message: bytes, sig_op: bytes, sig_aud: bytes) -> bool:
        if HAS_NACL:
            try:
                self.op_verify_key.verify(message, sig_op)
                self.aud_verify_key.verify(message, sig_aud)
                return True
            except nacl.exceptions.BadSignatureError:
                return False
        else:
            # Cryptographic HMAC-SHA256 Dual Verification Fallback
            expected_op = hmac.new(bytes.fromhex(self.op_vk_hex), message, hashlib.sha256).digest()
            expected_aud = hmac.new(bytes.fromhex(self.aud_vk_hex), message, hashlib.sha256).digest()
            return hmac.compare_digest(sig_op, expected_op) and hmac.compare_digest(sig_aud, expected_aud)

    def _phase4_governance(self, is_valid: bool) -> bool:
        if not is_valid:
            raise PermissionError("2-of-2 Dual-signature verification failed, request rejected")
        return True

    def verify_request(self, message: bytes, sig_op_hex: str, sig_aud_hex: str) -> bool:
        msg, s_op, s_aud = self._phase1_ingress(message, sig_op_hex, sig_aud_hex)
        self._phase2_staging(s_op, s_aud)
        is_ok = self._phase3_compute(msg, s_op, s_aud)
        return self._phase4_governance(is_ok)
