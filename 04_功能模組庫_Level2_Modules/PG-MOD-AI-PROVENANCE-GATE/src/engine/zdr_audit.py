import ctypes
import hashlib
import time


class ZDRAuditGuard:
    """Enforces 2-Pass physical memory overwrite (0xAA -> 0x00) on host staging buffers."""

    @staticmethod
    def purge_buffer(buffer: bytearray) -> str:
        size = len(buffer)
        if size == 0:
            return hashlib.sha256(b"EMPTY_ZDR").hexdigest()

        raw_addr = ctypes.addressof(ctypes.c_char.from_buffer(buffer))
        # Pass 1: 0xAA pattern overwrite
        ctypes.memset(raw_addr, 0xAA, size)
        # Pass 2: 0x00 zeroing overwrite
        ctypes.memset(raw_addr, 0x00, size)

        # Verify zeroed state
        assert all(b == 0x00 for b in buffer), "ZDR Verification Failed: Non-zero residual bytes detected."
        receipt_payload = f"ZDR_2PASS_OK|BYTES={size}|TS={time.time_ns()}".encode("ascii")
        return hashlib.sha256(receipt_payload).hexdigest()