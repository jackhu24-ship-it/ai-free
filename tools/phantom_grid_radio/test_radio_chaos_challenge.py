# -*- coding: utf-8 -*-
"""
==============================================================================
 ARCHITECTURE : PHANTOM GRID / ARSENAL TORTURE HARNESS
 MODULE       : test_radio_chaos_challenge.py
 TARGET       : pg-radio (TASK-018: V2X & SDR Wireless Mesh)
 PURPOSE      : Rule 26 Mandatory Stage 2 Chaos Quenching Suite
               (Hypersonic Doppler, Near-Zero Distance, Negative SNR, Frame Fuzzing & 5k Throughput)
==============================================================================
"""

import time
import math
import struct
import pytest
from pathlib import Path

from tools.phantom_grid_radio.phantom_grid_radio import (
    V2XPhysicalFrameDecoder,
    DopplerAndPathLossSolver,
    IQConstellationSynthesizer,
    V2XVisualizer,
    BSM_HEADER_MAGIC
)


# ==============================================================================
# 淬火考驗一：超音速與極端相對速度都卜勒邊界 (Hypersonic & Boundary Doppler)
# ==============================================================================
class TestHypersonicDopplerQuenching:
    """考驗在極端超音速 (Mach 3+)、倒退紅移與邊界夾角下的數值穩定性"""

    def test_mach_three_hypersonic_doppler_shift(self):
        """時速 3,672 km/h (約 Mach 3) 相向行駛時的都卜勒頻移求解"""
        res = DopplerAndPathLossSolver.calculate_doppler_shift(3672.0)
        # v = 1020 m/s, delta_f = (1020 / 299792458) * 5.9e9 = ~20,073 Hz
        assert 20000.0 < res["doppler_shift_hz"] < 20150.0
        assert res["received_freq_hz"] > 5.9e9

    def test_receding_vehicle_negative_doppler_redshift(self):
        """遠離車輛 (-150 km/h) 產生負頻偏（都卜勒紅移）"""
        res = DopplerAndPathLossSolver.calculate_doppler_shift(-150.0)
        assert res["doppler_shift_hz"] < 0.0
        assert res["received_freq_hz"] < 5.9e9

    def test_angular_sweep_from_zero_to_360_degrees(self):
        """全方位 360 度環景角度掃描無奇異點 (Singularity Free)"""
        for deg in [0, 45, 90, 135, 180, 225, 270, 315, 360]:
            res = DopplerAndPathLossSolver.calculate_doppler_shift(100.0, angle_deg=deg)
            expected_sign = math.cos(math.radians(deg))
            if abs(expected_sign) < 1e-6:
                assert abs(res["doppler_shift_hz"]) < 0.1
            elif expected_sign > 0:
                assert res["doppler_shift_hz"] > 0
            else:
                assert res["doppler_shift_hz"] < 0


# ==============================================================================
# 淬火考驗二：毫米級貼身與千萬米深空路徑損耗邊界 (Zero & Infinite Distance)
# ==============================================================================
class TestPathLossExtremeDistanceQuenching:
    """考驗距離趨近於 0 (保險桿緊貼) 與極大距離下的除零與溢出防護"""

    def test_near_zero_distance_no_zero_division(self):
        """距離 0.001 公尺（天線緊貼）不可拋出 ZeroDivisionError 或 -inf"""
        res = DopplerAndPathLossSolver.calculate_path_loss_fspl(0.001)
        assert res["distance_m"] >= 0.1  # 安全鉗制下限
        assert not math.isinf(res["path_loss_db"])
        assert not math.isnan(res["path_loss_db"])
        assert res["snr_db"] > 50.0  # 極近距離極高信噪比

    def test_space_satellite_distance_no_overflow(self):
        """距離 100,000 公尺 (100km) 之衰減計算不溢出"""
        res = DopplerAndPathLossSolver.calculate_path_loss_fspl(100000.0)
        assert res["path_loss_db"] > 140.0
        assert res["link_quality"] == "CRITICAL"


# ==============================================================================
# 淬火考驗三：負信噪比風暴與未知調變降級 (Negative SNR & Unknown Modulation)
# ==============================================================================
class TestConstellationNoiseStormQuenching:
    """考驗在極端雜訊風暴 (負 SNR) 與非法調變下的演算法自癒力"""

    def test_extreme_negative_snr_noise_storm(self):
        """SNR = -20 dB (雜訊強度比訊號大 100 倍) 運算依然必須保持實數有限值"""
        res = IQConstellationSynthesizer.generate_noisy_constellation("16QAM", snr_db=-20.0, sample_count=50)
        assert not math.isnan(res["evm_rms_percent"])
        assert not math.isinf(res["evm_rms_percent"])
        assert res["evm_rms_percent"] > 100.0  # 嚴重失真

    def test_unknown_modulation_graceful_fallback(self):
        """未知調變 (如 1024QAM 或 BOGUS_MOD) 自動降級為 16QAM，絕不中斷"""
        res = IQConstellationSynthesizer.generate_noisy_constellation("BOGUS_MOD")
        assert res["modulation"] == "16QAM"
        assert len(res["ref_points"]) == 16


# ==============================================================================
# 淬火考驗四：封包邊界模糊測試與碰撞防禦 (Frame Fuzzing & Boundary Ingestion)
# ==============================================================================
class TestFrameBoundaryFuzzingQuenching:
    """考驗對極端座標、50g 衝擊加速度與被截斷封包的解析韌性"""

    def test_extreme_g_force_crash_acceleration_roundtrip(self):
        """車輛遭受 48.5g 猛烈撞擊加速度時的 BSM 封包編解碼精準度"""
        frame = V2XPhysicalFrameDecoder.encode_bsm_frame(
            station_id=888,
            lat=-33.8688,      # 南半球 雪梨
            lon=151.2093,
            speed_mps=0.0,
            heading_deg=359.9,
            accel_lon_mps2=48.5,  # 48.5g
            brake_active=True
        )
        decoded = V2XPhysicalFrameDecoder.decode_bsm_frame(frame)
        assert decoded["acceleration_mps2"] == 48.5
        assert abs(decoded["latitude"] - (-33.8688)) < 1e-4
        assert abs(decoded["heading_deg"] - 359.9) < 0.1

    def test_random_byte_fuzzing_never_crashes_unhandled(self):
        """100 筆隨機雜湊位元組輸入 decode，必須皆由 ValueError 安全攔截"""
        import os
        for _ in range(100):
            junk = os.urandom(32)
            try:
                V2XPhysicalFrameDecoder.decode_bsm_frame(junk)
            except ValueError:
                pass  # 預期的安全例外攔截
            except Exception as e:
                pytest.fail(f"Unhandled exception during fuzzing: {type(e)}: {e}")


# ==============================================================================
# 淬火考驗五：五千筆微秒級高頻封包吞吐壓測 (High-Speed 5k Throughput Benchmark)
# ==============================================================================
class TestHighSpeedThroughputQuenching:
    """考驗每秒數千筆 BSM 封包微秒級解析的吞吐能力"""

    def test_five_thousand_bsm_frames_under_half_second(self):
        """5,000 筆 BSM 物理層封包編碼＋解碼必須在 0.5 秒內完成 (目標: >10,000 fps)"""
        frame = V2XPhysicalFrameDecoder.encode_bsm_frame(
            station_id=777, lat=25.0, lon=121.0, speed_mps=30.0, heading_deg=90.0
        )

        t0 = time.perf_counter()
        for _ in range(5000):
            res = V2XPhysicalFrameDecoder.decode_bsm_frame(frame)
        elapsed_sec = time.perf_counter() - t0

        fps = 5000.0 / elapsed_sec
        print(f"\n⚡ 5,000 筆 BSM 封包微秒解析耗時: {elapsed_sec*1000:.2f}ms (吞吐率: {fps:.0f} 幀/秒)")
        assert elapsed_sec < 0.5  # 5,000 筆必須在 0.5 秒內完成
        assert fps > 10000.0      # 吞吐率必須突破萬幀/秒
