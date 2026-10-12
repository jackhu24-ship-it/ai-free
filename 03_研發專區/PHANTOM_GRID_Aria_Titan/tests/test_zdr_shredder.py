"""
==============================================================================
PHANTOM GRID :: UNIT TESTS FOR MODULE 2 (HARDWARE ZDR SHREDDER)
==============================================================================
"""

import unittest
import ctypes
import os
import sys

from modules.zdr_shredder.hardware_shredder import PhantomZDRHardwareShredder, zdr_hardware_shred


class TestZDRHardwareShredder(unittest.TestCase):
    def setUp(self):
        self.shredder = PhantomZDRHardwareShredder()

    def test_bytearray_shredding_and_zero_verification(self):
        """1. 測試 bytearray 物理銷毀與完全歸零"""
        raw = bytearray(b"\xde\xad\xbe\xef" * 256)
        res = self.shredder.shred(raw)
        
        self.assertEqual(res["purged_bytes"], len(raw))
        self.assertTrue(res["zero_verified"])
        self.assertEqual(res["zero_residual_rate"], 0.0)
        self.assertEqual(res["status"], "PURGE_CONFIRMED")
        self.assertTrue(res["proof_hash"].startswith("0x"))
        self.assertTrue(all(b == 0 for b in raw))

    def test_ctypes_array_shredding(self):
        """2. 測試 ctypes 原生記憶體陣列銷毀"""
        size = 1024
        c_buf = (ctypes.c_char * size)(*([b'X'] * size))
        res = self.shredder.shred(c_buf)
        
        self.assertEqual(res["purged_bytes"], size)
        self.assertTrue(res["zero_verified"])
        self.assertTrue(all(c_buf[i] == b'\x00' for i in range(size)))

    def test_memoryview_shredding(self):
        """3. 測試 memoryview 銷毀與微秒級性能"""
        raw = bytearray(os.urandom(8192))
        mv = memoryview(raw)
        res = self.shredder.shred(mv)
        
        self.assertTrue(res["zero_verified"])
        self.assertLess(res["elapsed_ms"], 10.0, "銷毀耗時超過 10.0ms 門檻！")
        self.assertTrue(res["self_healing_compliant"])
        self.assertEqual(raw, bytearray(8192))

    def test_zero_length_rejection(self):
        """4. 邊界測試：空緩衝區應拒絕並拋出 ValueError"""
        with self.assertRaises(ValueError):
            self.shredder.shred(bytearray())


if __name__ == "__main__":
    unittest.main()
