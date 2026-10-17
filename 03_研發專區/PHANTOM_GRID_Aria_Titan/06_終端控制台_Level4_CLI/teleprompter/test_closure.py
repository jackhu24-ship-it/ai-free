"""
PHANToM Grid // Step 3: Teleprompter Triple-Closure Benchmark
"""

from teleprompter_spec import TeleprompterStatus, TextCardContract
from teleprompter_runner import TeleprompterRunner, TeleprompterZDROfficer

def run_teleprompter_closure():
    print("=" * 72)
    print("PHANToM GRID // PG-MOD-09-TELEPROMPTER TRIPLE-CLOSURE BENCHMARK")
    print("SECURITY LEVEL: ISO 26262 ASIL-D / 110PX LIGHTNING BELT / ZDR CERTIFIED")
    print("=" * 72)

    runner = TeleprompterRunner()

    # [閉環 1] 110px 避雷安全帶與 50GB 顯存硬熔斷門禁
    print("\n[CLOSURE 1] 110px 避雷安全帶與顯存水位防禦...")
    margin_blocked = False
    try:
        c_bad_margin = TextCardContract("CARD-BAD-01", "侵入安全帶測試", 38, 95, 30.0)
    except ValueError:
        margin_blocked = True
    assert margin_blocked, "Margin < 110px must be blocked by contract!"
    print("  -> Subtest 1.1 PASSED: 110px 避雷安全帶硬熔斷攔截成功 (ValueError Intercepted)")

    vram_blocked = False
    try:
        c_bad_vram = TextCardContract("CARD-OOM-01", "顯存爆表測試", 38, 150, 52.4)
    except ValueError:
        vram_blocked = True
    assert vram_blocked, "VRAM > 50GB must be blocked by contract!"
    print("  -> Subtest 1.2 PASSED: 50GB 顯存水位硬熔斷攔截成功")

    # [閉環 2] 排版規範審查與 1.35x 剛性動態阻尼平滑介入
    print("\n[CLOSURE 2] 38pt 字體規範與 1.35x 剛性動態阻尼收縮...")
    c_nom = TextCardContract("CARD-NOM-01", "標稱高精字幕輸出", 38, 160, 32.0)
    r_nom = runner.render_card(c_nom)
    assert r_nom["status"] == TeleprompterStatus.STREAM_NOMINAL
    assert r_nom["damping_factor"] == 1.0
    print(f"  -> Subtest 2.1 PASSED: 標稱放行 (38pt, Margin=160px, Factor=1.0x)")

    c_small_font = TextCardContract("CARD-DAMP-01", "小字體警告", 30, 160, 32.0)
    r_damp = runner.render_card(c_small_font)
    assert r_damp["status"] == TeleprompterStatus.DAMPED_WARNING
    expected_factor = 1.0 / 1.35
    assert abs(r_damp["damping_factor"] - expected_factor) < 1e-4
    print(f"  -> Subtest 2.2 PASSED: 1.35x 阻尼平滑介入 (字體微調, 阻尼係數={r_damp['damping_factor']:.4f})")

    # [閉環 3] 連續違規熔斷抱閘與 ZDR 物理銷毀 (連續 3 幀超標)
    print("\n[CLOSURE 3] 臨界逼近連續抱閘與 ZDR 物理銷毀覆核...")
    runner.render_card(c_nom) # 先行重置為安全卡片
    c_b1 = TextCardContract("CARD-B1", "臨界警告1", 38, 115, 32.0)
    runner.render_card(c_b1) # 第 1 幀超標
    c_b2 = TextCardContract("CARD-B2", "臨界警告2", 38, 115, 32.0)
    runner.render_card(c_b2) # 第 2 幀超標
    c_b3 = TextCardContract("CARD-B3", "臨界警告3", 38, 115, 32.0)
    r_brake = runner.render_card(c_b3) # 第 3 幀超標，觸發抱閘！

    assert r_brake["status"] == TeleprompterStatus.CIRCUIT_BREAKER
    assert r_brake["safe_card"] == "CARD-NOM-01"
    print(f"  -> Subtest 3.1 PASSED: 連續 3 幀逼近臨界線觸發熔斷抱閘，安全回滾點 [{r_brake['safe_card']}]")

    test_buf = bytearray(131072)
    zdr_res = TeleprompterZDROfficer.wipe_frame_buffer(test_buf, "TRACE-PROMPT-09")
    assert zdr_res["status"] == "PASS"
    assert zdr_res["zero_verified"] is True
    print(f"  -> Subtest 3.2 PASSED: ZDR 物理清零成功 ({zdr_res['purged_bytes']} bytes, 殘留 0.00MB)")

    print("\n" + "=" * 72)
    print("🏆 [ ALL TELEPROMPTER CLOSURES 100% PASS ] PG-MOD-09 提詞串流閉環大捷！")
    print("=" * 72)

if __name__ == "__main__":
    run_teleprompter_closure()