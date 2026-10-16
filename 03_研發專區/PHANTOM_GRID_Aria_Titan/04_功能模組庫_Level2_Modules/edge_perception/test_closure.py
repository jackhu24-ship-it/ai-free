"""
PHANToM Grid // Step 3: Edge Sensor Feeder Triple-Closure Benchmark
"""

from edge_spec import EdgeStreamStatus, SensorFrameContract
from edge_runner import EdgePerceptionRunner, EdgeZDROfficer

def run_edge_closure():
    print("=" * 72)
    print("PHANToM GRID // PG-MOD-06-EDGE TRIPLE-CLOSURE BENCHMARK")
    print("SECURITY LEVEL: ISO 26262 ASIL-D / PTP IEEE-1588 / ZDR CERTIFIED")
    print("=" * 72)

    runner = EdgePerceptionRunner()

    # [閉環 1] PTP 時鐘偏差與 50GB 顯存硬熔斷門禁
    print("\n[CLOSURE 1] PTP 時鐘偏差與顯存熔斷門禁...")
    skew_blocked = False
    try:
        f_bad_skew = SensorFrameContract("FRAME-SKEW-01", 1000, 6.2, 0.04, 35.0)
    except ValueError:
        skew_blocked = True
    assert skew_blocked, "PTP Skew > 5.0ms must be blocked by contract!"
    print("  -> Subtest 1.1 PASSED: 5.0ms 時序偏差硬熔斷攔截成功")

    vram_blocked = False
    try:
        f_bad_vram = SensorFrameContract("FRAME-VRAM-01", 1001, 1.2, 0.04, 54.0)
    except ValueError:
        vram_blocked = True
    assert vram_blocked, "VRAM > 50GB must be blocked by contract!"
    print("  -> Subtest 1.2 PASSED: 50GB 顯存水位硬熔斷攔截成功")

    # [閉環 2] 幾何殘差審查與 1.35x 剛性動態阻尼平滑介入
    print("\n[CLOSURE 2] 對極幾何漂移與 1.35x 剛性動態阻尼收縮...")
    f_nom = SensorFrameContract("FRAME-NOM-01", 1002, 0.8, 0.04, 36.0)
    r_nom = runner.process_frame(f_nom)
    assert r_nom["status"] == EdgeStreamStatus.STREAM_NOMINAL
    assert r_nom["damping_factor"] == 1.0
    print(f"  -> Subtest 2.1 PASSED: 標稱放行 (e=0.04, Factor={r_nom['damping_factor']}x)")

    f_drift = SensorFrameContract("FRAME-DRIFT-01", 1003, 1.0, 0.11, 38.0)
    r_drift = runner.process_frame(f_drift)
    assert r_drift["status"] == EdgeStreamStatus.DAMPED_WARNING
    expected_factor = 1.0 / 1.35
    assert abs(r_drift["damping_factor"] - expected_factor) < 1e-4
    print(f"  -> Subtest 2.2 PASSED: 1.35x 阻尼平滑介入 (e=0.11, 阻尼係數={r_drift['damping_factor']:.4f})")

    # [閉環 3] 連續違規 Anchor Freeze 抱閘與 ZDR 物理銷毀
    print("\n[CLOSURE 3] 嚴重發散抱閘回滾與 ZDR 物理銷毀覆核...")
    f_b1 = SensorFrameContract("FRAME-B1", 1004, 1.1, 0.12, 38.0)
    runner.process_frame(f_b1)
    f_b2 = SensorFrameContract("FRAME-B2", 1005, 1.1, 0.13, 38.0)
    r_freeze = runner.process_frame(f_b2)
    assert r_freeze["status"] == EdgeStreamStatus.ANCHOR_FREEZE
    assert r_freeze["safe_anchor"] == "FRAME-NOM-01"
    print(f"  -> Subtest 3.1 PASSED: 連續 3 幀漂移觸發 Anchor Freeze，安全回滾點 [{r_freeze['safe_anchor']}]")

    test_buf = bytearray(65536)
    zdr_res = EdgeZDROfficer.wipe_sliding_window(test_buf, "TRACE-EDGE-06")
    assert zdr_res["status"] == "PASS"
    assert zdr_res["zero_verified"] is True
    print(f"  -> Subtest 3.2 PASSED: ZDR 物理清零成功 ({zdr_res['purged_bytes']} bytes, 殘留 0.00MB)")

    print("\n" + "=" * 72)
    print("🏆 [ ALL EDGE CLOSURES 100% PASS ] PG-MOD-06 邊緣感知資料流閉環大捷！")
    print("=" * 72)

if __name__ == "__main__":
    run_edge_closure()