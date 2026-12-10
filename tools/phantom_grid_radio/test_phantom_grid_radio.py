# -*- coding: utf-8 -*-
"""
==============================================================================
 ARCHITECTURE : PHANTOM GRID / ARSENAL UNIT TESTS
 MODULE       : test_phantom_grid_radio.py
 TARGET       : pg-radio (TASK-018: V2X & SDR Wireless Mesh)
 PURPOSE      : Stage 1 Functional Verification & RF Physics Unit Tests
==============================================================================
"""

import math
import json
import pytest
from pathlib import Path

from tools.phantom_grid_radio.phantom_grid_radio import (
    V2XPhysicalFrameDecoder,
    DopplerAndPathLossSolver,
    IQConstellationSynthesizer,
    V2XVisualizer,
    CARRIER_FREQ_DEFAULT_HZ,
    BSM_HEADER_MAGIC,
    VERSION
)


# ==============================================================================
# 1. BSM Frame Encoding & Decoding Tests
# ==============================================================================
def test_bsm_frame_roundtrip():
    """Encodes BSM frame and verifies 100% telemetry fidelity upon decode."""
    encoded = V2XPhysicalFrameDecoder.encode_bsm_frame(
        station_id=1001,
        lat=25.033964,
        lon=121.564472,
        speed_mps=27.78,       # ~100 km/h
        heading_deg=180.5,
        accel_lon_mps2=-2.5,   # Braking
        brake_active=True
    )
    assert len(encoded) == 27
    
    decoded = V2XPhysicalFrameDecoder.decode_bsm_frame(encoded)
    assert decoded["valid"] is True
    assert decoded["station_id"] == 1001
    assert abs(decoded["latitude"] - 25.033964) < 1e-6
    assert abs(decoded["longitude"] - 121.564472) < 1e-6
    assert abs(decoded["speed_mps"] - 27.78) < 0.05
    assert decoded["speed_kmh"] == 100.01
    assert abs(decoded["heading_deg"] - 180.5) < 0.05
    assert decoded["acceleration_mps2"] == -2.5
    assert decoded["brake_active"] is True


def test_bsm_invalid_magic_header_rejected():
    """Frames without valid V2X1 magic header must be rejected."""
    bad_frame = b"\x00\x00\x00\x00" + b"\x00" * 23
    with pytest.raises(ValueError, match="Invalid V2X magic header"):
        V2XPhysicalFrameDecoder.decode_bsm_frame(bad_frame)


def test_bsm_crc32_tamper_detected():
    """1-bit corruption in payload must trigger CRC-32 mismatch."""
    encoded = bytearray(V2XPhysicalFrameDecoder.encode_bsm_frame(
        station_id=99, lat=24.0, lon=120.0, speed_mps=15.0, heading_deg=0.0
    ))
    # Corrupt payload byte
    encoded[10] ^= 0xFF
    with pytest.raises(ValueError, match="CRC-32 mismatch"):
        V2XPhysicalFrameDecoder.decode_bsm_frame(bytes(encoded))


def test_bsm_truncated_frame_rejected():
    """Frames shorter than 27 bytes must raise ValueError."""
    with pytest.raises(ValueError, match="too short"):
        V2XPhysicalFrameDecoder.decode_bsm_frame(b"SHORT_DATA")


# ==============================================================================
# 2. Doppler & Path Loss Solver Tests
# ==============================================================================
def test_doppler_shift_stationary_vehicle():
    """0 km/h relative velocity yields exactly 0.0 Hz Doppler shift."""
    res = DopplerAndPathLossSolver.calculate_doppler_shift(0.0)
    assert res["doppler_shift_hz"] == 0.0
    assert res["doppler_shift_ppm"] == 0.0
    assert res["carrier_freq_ghz"] == 5.9


def test_doppler_shift_at_120_kmh():
    """120 km/h (33.33 m/s) at 5.9GHz yields approx +656.0 Hz shift."""
    res = DopplerAndPathLossSolver.calculate_doppler_shift(120.0, carrier_freq_hz=5.9e9)
    # delta_f = (33.333 / 299792458) * 5.9e9 = 656.0 Hz
    assert 650.0 < res["doppler_shift_hz"] < 665.0
    assert res["relative_speed_kmh"] == 120.0


def test_doppler_shift_cross_traffic_90_degrees():
    """Cross traffic perpendicular to line-of-sight has cos(90)=0, zero Doppler."""
    res = DopplerAndPathLossSolver.calculate_doppler_shift(100.0, angle_deg=90.0)
    assert abs(res["doppler_shift_hz"]) < 0.01


def test_path_loss_fspl_distance_scaling():
    """FSPL increases monotonically with distance."""
    pl_10m = DopplerAndPathLossSolver.calculate_path_loss_fspl(10.0)
    pl_100m = DopplerAndPathLossSolver.calculate_path_loss_fspl(100.0)
    pl_500m = DopplerAndPathLossSolver.calculate_path_loss_fspl(500.0)

    assert pl_10m["path_loss_db"] < pl_100m["path_loss_db"] < pl_500m["path_loss_db"]
    assert pl_10m["rssi_dbm"] > pl_100m["rssi_dbm"] > pl_500m["rssi_dbm"]
    assert pl_10m["link_quality"] == "EXCELLENT"


# ==============================================================================
# 3. I/Q Constellation & EVM Tests
# ==============================================================================
def test_qpsk_constellation_geometry():
    """QPSK produces 4 distinct reference points with normalized power."""
    data = IQConstellationSynthesizer.generate_noisy_constellation("QPSK", snr_db=30.0, sample_count=100)
    assert data["modulation"] == "QPSK"
    assert len(data["ref_points"]) == 4
    assert len(data["symbols"]) == 100
    assert data["evm_rms_percent"] < 5.0  # High SNR -> Low EVM


def test_16qam_constellation_geometry():
    """16-QAM produces 16 distinct reference points."""
    data = IQConstellationSynthesizer.generate_noisy_constellation("16QAM", snr_db=20.0, sample_count=200)
    assert data["modulation"] == "16QAM"
    assert len(data["ref_points"]) == 16
    assert len(data["symbols"]) == 200


def test_evm_degradation_with_lower_snr():
    """Lower SNR must produce strictly higher EVM distortion."""
    data_high_snr = IQConstellationSynthesizer.generate_noisy_constellation("16QAM", snr_db=30.0)
    data_low_snr = IQConstellationSynthesizer.generate_noisy_constellation("16QAM", snr_db=10.0)

    assert data_low_snr["evm_rms_percent"] > data_high_snr["evm_rms_percent"]
    assert data_low_snr["evm_db"] > data_high_snr["evm_db"]


# ==============================================================================
# 4. Pure Vector SVG Rendering Tests
# ==============================================================================
def test_render_spectrum_constellation_svg(tmp_path):
    """Generates complete valid SVG HUD without errors."""
    out_svg = tmp_path / "test_constellation.svg"
    const_data = IQConstellationSynthesizer.generate_noisy_constellation("16QAM", snr_db=24.0)
    dop_data = DopplerAndPathLossSolver.calculate_doppler_shift(120.0)
    pl_data = DopplerAndPathLossSolver.calculate_path_loss_fspl(150.0)

    svg_content = V2XVisualizer.render_spectrum_constellation_svg(const_data, dop_data, pl_data, out_svg)
    assert out_svg.exists()
    assert "<svg" in svg_content
    assert "</svg>" in svg_content
    assert 'viewBox="0 0 1000 650"' in svg_content
    assert "PHANTOM GRID :: V2X C-V2X / DSRC" in svg_content
    assert "I/Q CONSTELLATION [16QAM]" in svg_content
    assert "DOPPLER SHIFT SPECTRUM" in svg_content
    assert "V2V MESH LINK TELEMETRY" in svg_content
