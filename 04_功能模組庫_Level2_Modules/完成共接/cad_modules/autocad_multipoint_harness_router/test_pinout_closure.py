# -*- coding: utf-8 -*-
"""
PHANToM Grid :: PG-MOD-CAD-01 (autocad_pinout_engine)
Step 3: 五大工程閉環測試 (test_pinout_closure.py)
閉環一：空腳過濾與標籤鄰域探測精度閉環
閉環二：選集圖元上限 (>2000) 硬熔斷阻斷閉環
閉環三：ZDR 物理覆寫 0.00MB 與不可篡改雜湊收執閉環
閉環四：等比縮放安全邊界邊距閉環
閉環五：4 大開放式擴充接口 (Hook) 熱插拔隨插即用閉環
"""

import sys
import unittest
from pinout_runner import PinoutEngineRunner, SelectionOverflowMeltdown
from pinout_spec import MIN_SCALE_FACTOR


class TestPinoutEngineClosure(unittest.TestCase):
    def setUp(self):
        self.runner = PinoutEngineRunner(scale_factor=0.5)

    def test_closure_01_empty_pin_drop(self):
        """閉環一：驗證無標籤或標記 NC 之空腳 100% 物理拋棄"""
        raw = [
            {"type": "CIRCLE", "x": 10.0, "y": 10.0, "r": 1.5, "handle": "0x01"},
            {"type": "TEXT", "x": 11.0, "y": 11.0, "text": "PIN_A"},  # 有效腳
            {"type": "CIRCLE", "x": 50.0, "y": 50.0, "r": 1.5, "handle": "0x02"},  # 無文字 -> 空腳
            {"type": "CIRCLE", "x": 80.0, "y": 80.0, "r": 1.5, "handle": "0x03"},
            {"type": "TEXT", "x": 81.0, "y": 81.0, "text": "NC"},     # 標註 NC -> 空腳
        ]
        res = self.runner.process_connector_layout(raw)
        self.assertEqual(res.active_pins_count, 1, "有效引腳應僅有 1 個 (PIN_A)")
        self.assertEqual(res.empty_pins_dropped, 2, "空腳應精準過濾 2 顆")
        print("  [✔] 閉環一 PASS: 空腳 100% 物理過濾驗證成功")

    def test_closure_02_selection_overflow_meltdown(self):
        """閉環二：驗證圖元超過 2000 個觸發硬熔斷"""
        overflow_raw = [{"type": "CIRCLE", "x": float(i), "y": 0.0} for i in range(2001)]
        with self.assertRaises(SelectionOverflowMeltdown):
            self.runner.process_connector_layout(overflow_raw)
        self.assertEqual(self.runner.state, "CIRCUIT_BREAKER_TRIPPED")
        print("  [✔] 閉環二 PASS: 選集圖元超標 2000 硬熔斷防禦成功")

    def test_closure_03_zdr_physical_wipe(self):
        """閉環三：驗證 ZDR 物理銷毀與 0.00MB 殘留"""
        raw = [
            {"type": "CIRCLE", "x": 20.0, "y": 20.0, "r": 1.5},
            {"type": "TEXT", "x": 21.0, "y": 20.5, "text": "SIGNAL_TX"}
        ]
        res = self.runner.process_connector_layout(raw)
        self.assertEqual(res.zdr_leak_bytes, 0, "ZDR 記憶體殘留量必須嚴格等於 0 Bytes")
        self.assertTrue(res.receipt_hash.startswith("PG-RECEIPT-CAD-0x"))
        print(f"  [✔] 閉環三 PASS: ZDR 殘留 0.00MB，簽發收執: {res.receipt_hash}")

    def test_closure_04_scale_boundary(self):
        """閉環四：驗證縮小比例不會被設為小於 0.05x 的穿透值"""
        risky_runner = PinoutEngineRunner(scale_factor=0.01)
        self.assertEqual(risky_runner.scale_factor, MIN_SCALE_FACTOR, "應強制鉗位在 0.05x 最小防破框門檻")
        print("  [✔] 閉環四 PASS: 幾何縮放比例安全鉗位保護生效")

    def test_closure_05_extension_hook_slot(self):
        """閉環五：驗證預留擴充接口 (Hook) 隨插即用與主體零破壞性"""
        hook_triggered = {"count": 0}

        def dummy_erp_plugin(res, pins):
            hook_triggered["count"] += 1
            hook_triggered["received_pins"] = len(pins)

        self.runner.register_hook("bom_export", dummy_erp_plugin)
        raw = [
            {"type": "CIRCLE", "x": 10.0, "y": 10.0, "r": 1.5, "handle": "0x01"},
            {"type": "TEXT", "x": 11.0, "y": 11.0, "text": "PIN_EXT"}
        ]
        self.runner.process_connector_layout(raw)

        self.assertEqual(hook_triggered["count"], 1, "擴充接口應被精確觸發 1 次")
        self.assertEqual(hook_triggered["received_pins"], 1, "擴充接口應正確接收有效引腳資料")
        print("  [✔] 閉環五 PASS: 預留擴充接口 (Extension Hook) 熱插拔驗證 100% 成功！")


if __name__ == "__main__":
    print("\n======================================================================")
    print("🛡️ PG-MOD-CAD-01 :: Step 3 五大工程閉環自動化驗證啟動")
    print("======================================================================")
    suite = unittest.TestLoader().loadTestsFromTestCase(TestPinoutEngineClosure)
    runner = unittest.TextTestRunner(verbosity=0)
    result = runner.run(suite)
    if result.wasSuccessful():
        print("======================================================================")
        print("✔ [ ALL 5 CLOSURES 100% PASS ] 五大閉環全部合格，無死角通關！")
        print("======================================================================\n")
    else:
        sys.exit(1)