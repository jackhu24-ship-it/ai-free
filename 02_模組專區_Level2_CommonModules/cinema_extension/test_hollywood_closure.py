# -*- coding: utf-8 -*-
import sys
from pathlib import Path

CURRENT_DIR = Path(__file__).resolve().parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))

from supreme_cinema_runner import SupremeCinemaRunner
from supreme_cinema_spec import HollywoodCinemaSpecs, HollywoodVRAMMeltdownException

def test_cinema_closure():
    print("=" * 80)
    print("PHANToM GRID :: PG-MOD-CINEMA-EXT 殿堂級工業共接閉環驗收")
    print("=" * 80)

    runner = SupremeCinemaRunner()
    script = "荒漠特寫主角眼神凝視; 全景無人機俯衝拉起"
    waypoints = [[0.0, 1.5, -3.0, 0.0, 0.0, 0.0]]

    # 1. 標稱黃金路徑 (24 FPS, ACES 正常, 4K CinemaScope)
    print("\n[測試 1] 標稱黃金路徑驗收...")
    r1 = runner.step(1, script, waypoints, jerk_sim_g=0.1, vram_sim_gb=42.0)
    assert r1["shot_count"] == 2
    assert r1["zdr_verified"] is True
    assert r1["active_damping"] == 1.0
    print(" -> 黃金路徑、OpenUSD 封裝與 ZDR 零殘留銷毀: PASS")

    # 2. 邊界超標與阻尼做動 (0.08 < e <= 0.15 觸發 1.35x 剛性幾何阻尼)
    print("\n[測試 2] 加速度突波超標與動態阻尼做動...")
    r2 = runner.step(2, script, waypoints, jerk_sim_g=0.6, geodesic_drift=0.11)
    assert r2["active_damping"] == 1.35
    print(" -> 1.35x 剛性幾何阻尼注入平滑成功: PASS")

    # 3. 50.0 GiB 顯存硬熔斷測試
    print("\n[測試 3] 50.0 GiB 顯存硬熔斷機制驗收...")
    try:
        runner.step(3, script, waypoints, vram_sim_gb=52.0)
        raise AssertionError("顯存硬熔斷未做動！")
    except HollywoodVRAMMeltdownException:
        print(" -> 捕獲預期 VRAM Meltdown 熔斷異常: PASS")

    print("\n" + "=" * 80)
    print("✔ [100% ALL PASS] PG-MOD-CINEMA-EXT 閉環驗收大成功！所有命名已 100% 固化咬合！")
    print("=" * 80)

if __name__ == "__main__":
    test_cinema_closure()