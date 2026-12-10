import unittest
import os
import sys
from modules.zdr.hardware_shredder import PhantomZDRHardwareShredder, zdr_hardware_shred

class TestZDRHardwareShredderClosure(unittest.TestCase):
    def setUp(self):
        self.shredder = PhantomZDRHardwareShredder(enable_mlock=True)
        self.payload_size = 1024 * 1024  # 1MB 敏感緩衝區

    def test_complete_destruction_and_zero_residual(self):
        """1. 物理覆寫有效性與殘留歸零校驗"""
        secret_data = bytearray(os.urandom(self.payload_size))
        # 確保初始非零
        self.assertNotEqual(secret_data, bytearray(self.payload_size))
        
        res = self.shredder.execute_shred(secret_data)
        
        self.assertEqual(res["status"], "PURGED_AND_VERIFIED")
        self.assertTrue(res["zero_integrity_passed"])
        self.assertEqual(secret_data, bytearray(self.payload_size), "實體記憶體殘留未完全清零！")
        self.assertTrue(res["sla_compliant"], f"銷毀耗時超出 SLA: {res['purge_latency_ms']} ms")

    def test_immutable_buffer_rejection(self):
        """2. 唯讀物件安全拒收攔截 (Phase 1 閘門防禦)"""
        immutable_secret = b"SUPER_SECRET_PAYLOAD_UNTOUCHABLE"
        with self.assertRaises(ValueError):
            self.shredder.execute_shred(immutable_secret)

    def test_readonly_memoryview_rejection(self):
        """3. 唯讀 memoryview 攔截防護"""
        immutable_bytes = b"IMMUTABLE_MEMORYVIEW_PROTECTED"
        readonly_mv = memoryview(immutable_bytes)
        with self.assertRaises((PermissionError, ValueError)):
            self.shredder.execute_shred(readonly_mv)

    def test_zero_length_rejection(self):
        """4. 零長度空緩衝區攔截防護"""
        with self.assertRaises(ValueError):
            self.shredder.execute_shred(bytearray())

    def test_latency_under_extreme_load(self):
        """5. 極端大容量 (8MB) 記憶體銷毀延遲基準校驗"""
        large_buffer = bytearray(os.urandom(8 * 1024 * 1024))
        res = self.shredder.execute_shred(large_buffer)
        
        self.assertTrue(res["zero_integrity_passed"])
        self.assertLess(res["purge_latency_ms"], 85.0, "8MB 銷毀時間違反硬指標門檻！")

    def test_latency_under_extreme_16mb_load(self):
        """6. 極限大容量 (16MB) 記憶體銷毀延遲基準校驗 (< 85ms)"""
        extreme_buffer = bytearray(os.urandom(16 * 1024 * 1024))
        res = self.shredder.execute_shred(extreme_buffer)
        
        self.assertEqual(res["status"], "PURGED_AND_VERIFIED")
        self.assertTrue(res["zero_integrity_passed"])
        self.assertEqual(res["zero_residual_rate"], 0.0)
        self.assertLess(res["purge_latency_ms"], 85.0, "16MB 銷毀時間違反硬指標門檻！")

    def test_multi_pass_nist_patterns_verification(self):
        """7. NIST SP 800-88 多輪穿透覆寫完全歸零驗證"""
        buf = bytearray(b"\xFF\xAA\x55\x12" * 4096)
        res = self.shredder.execute_shred(buf)
        self.assertTrue(res["zero_integrity_passed"])
        self.assertEqual(res["zero_residual_rate"], 0.0)
        self.assertEqual(buf, bytearray(len(buf)))

    def test_compatibility_interface_and_helper(self):
        """8. 相容介面 (.shred / zdr_hardware_shred) 覆蓋驗證"""
        raw = bytearray(b"SENSITIVE_AI_WEIGHT_DATA" * 64)
        res1 = self.shredder.shred(raw)
        self.assertTrue(res1["zero_verified"])
        self.assertEqual(res1["zero_residual_rate"], 0.0)

        raw2 = bytearray(b"FAST_HELPER_SHRED" * 32)
        res2 = zdr_hardware_shred(raw2)
        self.assertTrue(res2["zero_integrity_passed"])

    def test_chaos_stress_1500_cycles_zero_residual(self):
        """9. 1,500 次高頻物理抹除極限混沌壓測 (0 崩潰、0 洩漏、殘留率 0.000000%)"""
        cycles = 1500
        buffer_size = 32768  # 32 KB 高頻突發緩衝區
        latencies = []
        
        for i in range(cycles):
            # 注入交替種子位元
            seed_byte = (i % 255) + 1
            buf = bytearray([seed_byte] * buffer_size)
            
            # 執行物理抹除
            res = self.shredder.execute_shred(buf)
            
            # 剛性斷言每輪指標
            self.assertEqual(res["status"], "PURGED_AND_VERIFIED")
            self.assertTrue(res["zero_integrity_passed"], f"第 {i+1} 輪混沌壓測檢測到殘留！")
            self.assertEqual(res["zero_residual_rate"], 0.0)
            self.assertEqual(buf, bytearray(buffer_size), f"第 {i+1} 輪底層實體記憶體未完全清零！")
            latencies.append(res["purge_latency_ms"])
            
        max_latency = max(latencies)
        self.assertLess(max_latency, 85.0, f"混沌壓測最大延遲超標: {max_latency} ms")
        self.assertEqual(len(latencies), cycles)

if __name__ == "__main__":
    unittest.main()
