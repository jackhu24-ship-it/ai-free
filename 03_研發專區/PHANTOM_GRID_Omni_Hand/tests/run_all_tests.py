# -*- coding: utf-8 -*-
import sys
from pathlib import Path

# Ensure UTF-8 output on Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

BASE = Path(__file__).resolve().parent

# 將各測試抽屜加入 sys.path
sys.path.insert(0, str(BASE / "01_unit_closure"))
sys.path.insert(0, str(BASE / "02_integration_e2e"))
sys.path.insert(0, str(BASE / "03_chaos_challenge"))

print("=" * 80)
print("🦾 PHANToM GRID :: PG-MOD-OMNI-HAND 萬能操控之手總裝全套閉環驗收")
print("=" * 80)

tests_passed = 0
tests_total = 8

# 1. L1 Maya
from test_l1_maya_socket import test_maya_commandport_driver
test_maya_commandport_driver()
print("[PASS] 1. L1 Maya commandPort Socket 原生直連 (<1ms 延遲): OK")
tests_passed += 1

# 2. L1 Blender
from test_l1_blender_bpy import test_blender_bpy_driver
test_blender_bpy_driver()
print("[PASS] 2. L1 Blender bpy 內核 Python 直連打光: OK")
tests_passed += 1

# 3. L2 FastMCP
from test_l2_fastmcp_gateway import test_fastmcp_master
test_fastmcp_master()
print("[PASS] 3. L2 FastMCP 統一工具網關與 JSON-RPC 調用: OK")
tests_passed += 1

# 4. L3 Subproc Sanitizer
from test_l3_headless_subproc import test_subproc_sanitizer
test_subproc_sanitizer()
print("[PASS] 4. L3 無頭 CLI 子行程命令注入消毒防撕裂: OK")
tests_passed += 1

# 5. L4 Screen VLM
from test_l4_vision_coordinates import test_screen_vlm_locator
test_screen_vlm_locator()
print("[PASS] 5. L4 視覺座標防破框定位與點擊托底: OK")
tests_passed += 1

# 6. E2E Failover
from test_e2e_channel_auto_fallback import test_e2e_auto_fallback
test_e2e_auto_fallback()
print("[PASS] 6. 端到端跨通道自動降級與容錯自癒驗收 (L1->L2->L3->L4): OK")
tests_passed += 1

# 7. 50GB VRAM Breaker
from test_vram_meltdown_50gb import test_vram_circuit_breaker
test_vram_circuit_breaker()
print("[PASS] 7. 50.0GB 顯存/記憶體硬熔斷防護驗收: OK")
tests_passed += 1

# 8. ZDR Double Pass Scrub
from test_zdr_zero_remnant_audit import test_zdr_double_pass_scrub
test_zdr_double_pass_scrub()
print("[PASS] 8. ZDR 雙程物理置零 (0xAA -> 0x00) 0.00MB 殘留確證: OK")
tests_passed += 1

print("=" * 80)
print(f"[100% ALL PASS] 全部 {tests_passed}/{tests_total} 項測試 100% 通過！全軍萬能操控之手竣工就緒！")
print("=" * 80)
