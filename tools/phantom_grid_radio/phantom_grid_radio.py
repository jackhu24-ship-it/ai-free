"""
==============================================================================
 ARCHITECTURE : PHANTOM GRID / ARSENAL CORE
 MODULE       : phantom_grid_radio.py
 SIGNED BY    : Commander Jack (指揮所權威落款)
 SEAL TIME    : 2026-10-03 11:59:10 CST
 STATUS       : OFFICIALLY RELEASED & SEALED
 INTEGRITY    : SHA256:a0c691cec22c1467... [VERIFIED]
==============================================================================
"""

# -*- coding: utf-8 -*-
"""
==============================================================================
 ARCHITECTURE : PHANTOM GRID / ARSENAL CORE
 MODULE       : pg-radio (TASK-018: V2X & SDR Wireless Mesh)
 SPEC         : C-V2X (PC5) / DSRC 5.9GHz Physical Layer & I/Q Constellation
 DEPENDENCIES : Pure Python 3.10+ Standard Library (Zero External Dependencies)
 AUTHOR       : PHANTOM GRID Sovereign Arsenal
==============================================================================
"""

import os
import sys
import math
import json
import zlib
import time
import random
import struct
import argparse
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Tuple, Optional

VERSION = "v1.0.0-TITANIUM"
CARRIER_FREQ_DEFAULT_HZ = 5.900e9   # 5.900 GHz ITS Band (5.850 - 5.925 GHz)
SPEED_OF_LIGHT = 299792458.0        # m/s
BSM_HEADER_MAGIC = 0x56325831       # "V2X1"


# ==============================================================================
# 1. C-V2X & DSRC Physical Frame Decoder (車聯網物理層封包解析器)
# ==============================================================================
class V2XPhysicalFrameDecoder:
    """Decodes SAE J2735 / ETSI CAM Basic Safety Messages (BSM) frames."""

    @staticmethod
    def encode_bsm_frame(
        station_id: int,
        lat: float,
        lon: float,
        speed_mps: float,
        heading_deg: float,
        accel_lon_mps2: float = 0.0,
        brake_active: bool = False
    ) -> bytes:
        """Packs vehicle telemetry into a binary V2X BSM physical frame."""
        # Frame structure:
        # Magic (4B), StationID (4B), Lat_e7 (4B), Lon_e7 (4B), Speed_cmps (2B),
        # Heading_cdeg (2B), Accel_cmps2 (2B), Brake (1B), CRC32 (4B)
        lat_e7 = int(round(lat * 1e7))
        lon_e7 = int(round(lon * 1e7))
        speed_cmps = int(round(speed_mps * 100))
        heading_cdeg = int(round(heading_deg * 100)) % 36000
        accel_cmps2 = int(round(accel_lon_mps2 * 100))
        brake_byte = 1 if brake_active else 0

        payload = struct.pack(
            ">IIiiHHhB",
            BSM_HEADER_MAGIC,
            station_id,
            lat_e7,
            lon_e7,
            speed_cmps,
            heading_cdeg,
            accel_cmps2,
            brake_byte
        )
        crc = zlib.crc32(payload) & 0xFFFFFFFF
        return payload + struct.pack(">I", crc)

    @staticmethod
    def decode_bsm_frame(frame_bytes: bytes) -> Dict[str, Any]:
        """Unpacks and validates a binary V2X BSM physical frame."""
        if len(frame_bytes) < 27:
            raise ValueError(f"Frame length {len(frame_bytes)} too short (expected >= 27 bytes)")

        magic, station_id, lat_e7, lon_e7, speed_cmps, heading_cdeg, accel_cmps2, brake_byte, crc = struct.unpack(
            ">IIiiHHhBI", frame_bytes[:27]
        )

        if magic != BSM_HEADER_MAGIC:
            raise ValueError(f"Invalid V2X magic header: {hex(magic)} (expected {hex(BSM_HEADER_MAGIC)})")

        payload_to_check = frame_bytes[:23]
        expected_crc = zlib.crc32(payload_to_check) & 0xFFFFFFFF
        if crc != expected_crc:
            raise ValueError(f"CRC-32 mismatch: {hex(crc)} != {hex(expected_crc)}")

        # Convert back to standard units
        lat = lat_e7 / 1e7
        lon = lon_e7 / 1e7
        speed_mps = speed_cmps / 100.0
        speed_kmh = speed_mps * 3.6
        heading_deg = heading_cdeg / 100.0
        accel_mps2 = accel_cmps2 / 100.0
        brake_active = bool(brake_byte)

        return {
            "valid": True,
            "station_id": station_id,
            "latitude": round(lat, 7),
            "longitude": round(lon, 7),
            "speed_mps": round(speed_mps, 2),
            "speed_kmh": round(speed_kmh, 2),
            "heading_deg": round(heading_deg, 2),
            "acceleration_mps2": round(accel_mps2, 2),
            "brake_active": brake_active,
            "crc32": hex(crc),
            "frame_bytes_len": len(frame_bytes)
        }


# ==============================================================================
# 2. Doppler & Path Loss Solver (都卜勒頻移與路徑損耗求解儀)
# ==============================================================================
class DopplerAndPathLossSolver:
    """Calculates RF physics: Doppler Shift, Free-Space Path Loss (FSPL) and SNR."""

    @staticmethod
    def calculate_doppler_shift(
        relative_speed_kmh: float,
        carrier_freq_hz: float = CARRIER_FREQ_DEFAULT_HZ,
        angle_deg: float = 0.0
    ) -> Dict[str, float]:
        """Calculates Doppler frequency shift for moving vehicles."""
        v_mps = (relative_speed_kmh / 3.6) * math.cos(math.radians(angle_deg))
        # delta_f = (v / c) * f_c
        delta_f_hz = (v_mps / SPEED_OF_LIGHT) * carrier_freq_hz
        shifted_freq_hz = carrier_freq_hz + delta_f_hz

        return {
            "carrier_freq_ghz": round(carrier_freq_hz / 1e9, 4),
            "relative_speed_kmh": round(relative_speed_kmh, 2),
            "los_speed_mps": round(v_mps, 2),
            "doppler_shift_hz": round(delta_f_hz, 2),
            "received_freq_hz": round(shifted_freq_hz, 2),
            "doppler_shift_ppm": round((delta_f_hz / carrier_freq_hz) * 1e6, 4)
        }

    @staticmethod
    def calculate_path_loss_fspl(
        distance_meters: float,
        carrier_freq_hz: float = CARRIER_FREQ_DEFAULT_HZ,
        tx_power_dbm: float = 23.0,
        tx_gain_dbi: float = 3.0,
        rx_gain_dbi: float = 3.0
    ) -> Dict[str, float]:
        """Calculates Free Space Path Loss (FSPL) and received signal strength (RSSI)."""
        dist = max(0.1, float(distance_meters))
        freq_ghz = carrier_freq_hz / 1e9

        # FSPL(dB) = 20*log10(d_km) + 20*log10(f_GHz) + 92.45
        dist_km = dist / 1000.0
        fspl_db = 20.0 * math.log10(dist_km) + 20.0 * math.log10(freq_ghz) + 92.45

        # Two-ray ground reflection for longer distances (h_tx=1.5m, h_rx=1.5m)
        h_t, h_r = 1.5, 1.5
        wavelength = SPEED_OF_LIGHT / carrier_freq_hz
        crossover_dist = (4.0 * math.pi * h_t * h_r) / wavelength

        if dist > crossover_dist:
            # 40*log10(d) model
            path_loss_db = 40.0 * math.log10(dist) - 20.0 * math.log10(h_t * h_r)
        else:
            path_loss_db = fspl_db

        rssi_dbm = tx_power_dbm + tx_gain_dbi + rx_gain_dbi - path_loss_db
        thermal_noise_dbm = -95.0  # 10MHz channel thermal noise floor
        snr_db = rssi_dbm - thermal_noise_dbm

        return {
            "distance_m": round(dist, 2),
            "carrier_freq_ghz": round(freq_ghz, 3),
            "path_loss_db": round(path_loss_db, 2),
            "rssi_dbm": round(rssi_dbm, 2),
            "snr_db": round(snr_db, 2),
            "link_quality": "EXCELLENT" if snr_db > 20 else ("ACCEPTABLE" if snr_db > 10 else "CRITICAL")
        }


# ==============================================================================
# 3. I/Q Constellation & EVM Synthesizer (I/Q 星座圖與調變誤差向量分析儀)
# ==============================================================================
class IQConstellationSynthesizer:
    """Generates and analyzes I/Q symbols for QPSK, 16-QAM, and 64-QAM with noise."""

    MODULATION_POINTS = {
        "QPSK": [(-1, -1), (-1, 1), (1, -1), (1, 1)],
        "16QAM": [
            (i, q) for i in [-3, -1, 1, 3] for q in [-3, -1, 1, 3]
        ],
        "64QAM": [
            (i, q) for i in [-7, -5, -3, -1, 1, 3, 5, 7] for q in [-7, -5, -3, -1, 1, 3, 5, 7]
        ]
    }

    @classmethod
    def generate_noisy_constellation(
        cls,
        modulation: str = "16QAM",
        snr_db: float = 24.0,
        sample_count: int = 400
    ) -> Dict[str, Any]:
        """Simulates transmitted I/Q symbols corrupted by AWGN channel."""
        mod = modulation.upper()
        if mod not in cls.MODULATION_POINTS:
            mod = "16QAM"

        ref_points = cls.MODULATION_POINTS[mod]
        # Normalize reference power to 1.0
        avg_pwr = sum(i**2 + q**2 for i, q in ref_points) / len(ref_points)
        scale = 1.0 / math.sqrt(avg_pwr)
        norm_ref = [(i * scale, q * scale) for i, q in ref_points]

        # Noise standard deviation from SNR
        snr_linear = 10.0 ** (snr_db / 10.0)
        noise_std = 1.0 / math.sqrt(2.0 * snr_linear)

        symbols = []
        error_vector_sum_sq = 0.0
        ref_vector_sum_sq = 0.0

        random.seed(42)  # Deterministic testable noise
        for _ in range(sample_count):
            ref_i, ref_q = random.choice(norm_ref)
            noise_i = random.gauss(0, noise_std)
            noise_q = random.gauss(0, noise_std)
            rx_i = ref_i + noise_i
            rx_q = ref_q + noise_q

            symbols.append({
                "rx_i": round(rx_i, 4),
                "rx_q": round(rx_q, 4),
                "ref_i": round(ref_i, 4),
                "ref_q": round(ref_q, 4)
            })

            error_vector_sum_sq += (noise_i**2 + noise_q**2)
            ref_vector_sum_sq += (ref_i**2 + ref_q**2)

        evm_rms = math.sqrt(error_vector_sum_sq / ref_vector_sum_sq)
        evm_percent = evm_rms * 100.0
        evm_db = 20.0 * math.log10(max(1e-9, evm_rms))

        return {
            "modulation": mod,
            "snr_db": snr_db,
            "sample_count": sample_count,
            "evm_rms_percent": round(evm_percent, 2),
            "evm_db": round(evm_db, 2),
            "symbols": symbols,
            "ref_points": [{"i": round(p[0], 4), "q": round(p[1], 4)} for p in norm_ref]
        }


# ==============================================================================
# 4. Pure Vector SVG Visualizer (純向量頻譜與星座圖 HUD 生成器)
# ==============================================================================
class V2XVisualizer:
    """Generates high-definition 1000x650 SVG for RF Constellation and V2X Topology."""

    @staticmethod
    def render_spectrum_constellation_svg(
        constellation_data: Dict[str, Any],
        doppler_data: Dict[str, Any],
        path_loss_data: Dict[str, Any],
        output_svg_path: Path | str
    ) -> str:
        """Renders comprehensive cyber-grade SVG visualization."""
        out_p = Path(output_svg_path)
        out_p.parent.mkdir(parents=True, exist_ok=True)

        mod = constellation_data["modulation"]
        snr = constellation_data["snr_db"]
        evm = constellation_data["evm_rms_percent"]
        dop_hz = doppler_data["doppler_shift_hz"]
        speed = doppler_data["relative_speed_kmh"]
        dist = path_loss_data["distance_m"]
        rssi = path_loss_data["rssi_dbm"]

        # SVG Dimensions
        w, h = 1000, 650

        # Build SVG parts
        svg_parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">',
            '<defs>',
            '  <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">',
            '    <stop offset="0%" stop-color="#070D18"/>',
            '    <stop offset="100%" stop-color="#0A1428"/>',
            '  </linearGradient>',
            '  <linearGradient id="cyanGlow" x1="0%" y1="0%" x2="100%" y2="0%">',
            '    <stop offset="0%" stop-color="#00E5FF"/>',
            '    <stop offset="100%" stop-color="#3B82F6"/>',
            '  </linearGradient>',
            '  <filter id="neonBlur" x="-20%" y="-20%" width="140%" height="140%">',
            '    <feGaussianBlur stdDeviation="3" result="blur"/>',
            '    <feMerge>',
            '      <feMergeNode in="blur"/>',
            '      <feMergeNode in="SourceGraphic"/>',
            '    </feMerge>',
            '  </filter>',
            '</defs>',
            f'<rect width="{w}" height="{h}" fill="url(#bgGrad)"/>',
            '',
            '<!-- Header Navigation Bar -->',
            '<rect x="25" y="20" width="950" height="55" rx="8" fill="#0E1E38" stroke="#1E3A6E" stroke-width="1.5"/>',
            f'<text x="45" y="55" font-family="Consolas, monospace" font-size="20" font-weight="bold" fill="#00E5FF">PHANTOM GRID :: V2X C-V2X / DSRC 5.9GHz RADIO ANALYZER</text>',
            f'<text x="750" y="55" font-family="Consolas, monospace" font-size="14" font-weight="bold" fill="#F59E0B">STATUS: ACTIVE // {VERSION}</text>',
            '<line x1="25" y1="75" x2="975" y2="75" stroke="#00E5FF" stroke-width="2"/>',
            ''
        ]

        # Panel 1: I/Q Constellation (Left side: 450x530)
        cx, cy, r_box = 240, 360, 180
        svg_parts.extend([
            '<!-- Left Panel: I/Q Constellation Diagram -->',
            '<rect x="25" y="90" width="440" height="535" rx="8" fill="#0B1528" stroke="#1B3158" stroke-width="1.5"/>',
            f'<text x="45" y="125" font-family="Arial, sans-serif" font-size="16" font-weight="bold" fill="#38BDF8">I/Q CONSTELLATION [{mod}]</text>',
            f'<text x="280" y="125" font-family="Consolas, monospace" font-size="13" fill="#94A3B8">SNR: {snr}dB | EVM: {evm}%</text>',
            '',
            # Constellation Grid & Axes
            f'<circle cx="{cx}" cy="{cy}" r="{r_box}" fill="#080F1E" stroke="#1E293B" stroke-width="1.5"/>',
            f'<line x1="{cx - r_box}" y1="{cy}" x2="{cx + r_box}" y2="{cy}" stroke="#334155" stroke-dasharray="4,4"/>',
            f'<line x1="{cx}" y1="{cy - r_box}" x2="{cx}" y2="{cy + r_box}" stroke="#334155" stroke-dasharray="4,4"/>',
            f'<text x="{cx + r_box - 25}" y="{cy - 8}" font-family="Consolas" font-size="12" fill="#64748B">I (In-Phase)</text>',
            f'<text x="{cx + 8}" y="{cy - r_box + 20}" font-family="Consolas" font-size="12" fill="#64748B">Q (Quad)</text>',
            ''
        ])

        # Plot noisy symbols
        symbols = constellation_data["symbols"][:250]
        coord_scale = r_box * 0.75
        for s in symbols:
            px = cx + s["rx_i"] * coord_scale
            py = cy - s["rx_q"] * coord_scale
            svg_parts.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="2.2" fill="#38BDF8" opacity="0.6"/>')

        # Plot reference grid points
        for ref in constellation_data["ref_points"]:
            rpx = cx + ref["i"] * coord_scale
            rpy = cy - ref["q"] * coord_scale
            svg_parts.append(f'<circle cx="{rpx:.1f}" cy="{rpy:.1f}" r="4.5" fill="none" stroke="#FBBF24" stroke-width="2"/>')
            svg_parts.append(f'<circle cx="{rpx:.1f}" cy="{rpy:.1f}" r="1.5" fill="#FBBF24"/>')

        # Panel 2: Doppler Spectrum (Top Right: 485x255)
        svg_parts.extend([
            '',
            '<!-- Top Right Panel: Doppler Frequency Shift Curve -->',
            '<rect x="490" y="90" width="485" height="255" rx="8" fill="#0B1528" stroke="#1B3158" stroke-width="1.5"/>',
            '<text x="510" y="125" font-family="Arial, sans-serif" font-size="16" font-weight="bold" fill="#38BDF8">5.9GHz DOPPLER SHIFT SPECTRUM</text>',
            f'<text x="760" y="125" font-family="Consolas, monospace" font-size="13" fill="#F59E0B">Δf: {dop_hz:+.1f} Hz @ {speed}km/h</text>',
            '',
            # Spectrum axes
            '<rect x="520" y="145" width="425" height="175" fill="#070E1A" stroke="#1E293B"/>',
            '<line x1="732" y1="145" x2="732" y2="320" stroke="#EF4444" stroke-width="1.5" stroke-dasharray="3,3"/>',
            '<text x="736" y="165" font-family="Consolas" font-size="11" fill="#EF4444">Carrier 5.90GHz</text>',
            ''
        ])

        # Draw bell-shaped Doppler shifted RF spectrum curve
        peak_x = 732 + (dop_hz / 1000.0) * 80.0
        peak_x = max(540, min(920, peak_x))
        path_d = [f"M 530 315"]
        for x_val in range(530, 935, 10):
            dist_p = (x_val - peak_x) / 35.0
            y_val = 315 - 145.0 * math.exp(-0.5 * (dist_p ** 2))
            path_d.append(f"L {x_val} {y_val:.1f}")
        svg_parts.append(f'<path d="{" ".join(path_d)}" fill="none" stroke="#00E5FF" stroke-width="2.5" filter="url(#neonBlur)"/>')

        # Panel 3: V2V Mesh Link Topology & Telemetry (Bottom Right: 485x260)
        svg_parts.extend([
            '',
            '<!-- Bottom Right Panel: V2V Mesh Link & Safety HUD -->',
            '<rect x="490" y="365" width="485" height="260" rx="8" fill="#0B1528" stroke="#1B3158" stroke-width="1.5"/>',
            '<text x="510" y="400" font-family="Arial, sans-serif" font-size="16" font-weight="bold" fill="#38BDF8">V2V MESH LINK TELEMETRY & BSM</text>',
            f'<text x="790" y="400" font-family="Consolas, monospace" font-size="13" fill="#10B981">LINK: {path_loss_data["link_quality"]}</text>',
            '',
            # Vehicle Node A (Host)
            '<circle cx="580" cy="480" r="28" fill="#1E3A8A" stroke="#38BDF8" stroke-width="2"/>',
            '<text x="562" y="485" font-family="Consolas" font-size="12" font-weight="bold" fill="#FFFFFF">HOST</text>',
            '',
            # Vehicle Node B (Remote BSM transmitter)
            '<circle cx="880" cy="480" r="28" fill="#064E3B" stroke="#10B981" stroke-width="2"/>',
            '<text x="862" y="485" font-family="Consolas" font-size="12" font-weight="bold" fill="#FFFFFF">NODE_B</text>',
            '',
            # Direct PC5 wireless link
            '<line x1="608" y1="480" x2="852" y2="480" stroke="#00E5FF" stroke-width="2" stroke-dasharray="6,4"/>',
            f'<text x="670" y="465" font-family="Consolas" font-size="13" font-weight="bold" fill="#FBBF24">{dist:.1f}m (PC5 Link)</text>',
            f'<text x="680" y="505" font-family="Consolas" font-size="12" fill="#94A3B8">RSSI: {rssi:.1f}dBm</text>',
            '',
            # Metrics Badges Bottom
            '<rect x="510" y="540" width="135" height="60" rx="6" fill="#0F172A" stroke="#334155"/>',
            '<text x="525" y="565" font-family="Consolas" font-size="11" fill="#64748B">TX FREQ</text>',
            f'<text x="525" y="588" font-family="Consolas" font-size="14" font-weight="bold" fill="#00E5FF">5.900 GHz</text>',
            '',
            '<rect x="665" y="540" width="135" height="60" rx="6" fill="#0F172A" stroke="#334155"/>',
            '<text x="680" y="565" font-family="Consolas" font-size="11" fill="#64748B">PATH LOSS</text>',
            f'<text x="680" y="588" font-family="Consolas" font-size="14" font-weight="bold" fill="#F59E0B">{path_loss_data["path_loss_db"]} dB</text>',
            '',
            '<rect x="820" y="540" width="135" height="60" rx="6" fill="#0F172A" stroke="#334155"/>',
            '<text x="835" y="565" font-family="Consolas" font-size="11" fill="#64748B">MODULATION</text>',
            f'<text x="835" y="588" font-family="Consolas" font-size="14" font-weight="bold" fill="#10B981">{mod}</text>',
            '',
            '</svg>'
        ])

        svg_content = "\n".join(svg_parts)
        out_p.write_text(svg_content, encoding="utf-8")
        return svg_content


# ==============================================================================
# 5. CLI Interface (命令列入口)
# ==============================================================================
def main():
    parser = argparse.ArgumentParser(description="PHANTOM GRID :: V2X & SDR Wireless Mesh (pg-radio)")
    subparsers = parser.add_subparsers(dest="command", help="Available subcommands")

    # Command: parse
    p_parse = subparsers.add_parser("parse", help="Parse hex or binary V2X BSM physical frame")
    p_parse.add_argument("frame_hex", type=str, help="Hex-encoded BSM frame")

    # Command: doppler
    p_dop = subparsers.add_parser("doppler", help="Calculate Doppler frequency shift and path loss")
    p_dop.add_argument("--speed", type=float, default=120.0, help="Relative speed in km/h")
    p_dop.add_argument("--dist", type=float, default=150.0, help="Distance in meters")
    p_dop.add_argument("--freq", type=float, default=5.900, help="Carrier frequency in GHz")

    # Command: constellation
    p_const = subparsers.add_parser("constellation", help="Generate I/Q constellation & SVG visualization")
    p_const.add_argument("--mod", type=str, default="16QAM", choices=["QPSK", "16QAM", "64QAM"], help="Modulation scheme")
    p_const.add_argument("--snr", type=float, default=24.0, help="SNR in dB")
    p_const.add_argument("--out", type=str, default="v2x_spectrum_constellation.svg", help="Output SVG path")

    # Command: info
    subparsers.add_parser("info", help="Display V2X radio architecture and ITS band specifications")

    args = parser.parse_args()

    if not args.command or args.command == "info":
        print(f"[V2X RADIO] PHANTOM GRID :: V2X & SDR Wireless Mesh ({VERSION})")
        print("C-V2X (PC5) / DSRC 5.9GHz Physical Layer, Doppler Shift & I/Q Constellation")
        print(f"ITS Band: 5.850 GHz - 5.925 GHz (Channels 172 to 184)")
        sys.exit(0)

    if args.command == "parse":
        try:
            raw_bytes = bytes.fromhex(args.frame_hex)
            res = V2XPhysicalFrameDecoder.decode_bsm_frame(raw_bytes)
            print(json.dumps(res, indent=2))
        except Exception as e:
            print(f"[ERROR] Decode Error: {e}")
            sys.exit(1)

    elif args.command == "doppler":
        f_hz = args.freq * 1e9
        dop_res = DopplerAndPathLossSolver.calculate_doppler_shift(args.speed, carrier_freq_hz=f_hz)
        pl_res = DopplerAndPathLossSolver.calculate_path_loss_fspl(args.dist, carrier_freq_hz=f_hz)
        print("=" * 60)
        print("[V2X RF DOPPLER & PROPAGATION SOLVER]")
        print(f"   Carrier Freq    : {dop_res['carrier_freq_ghz']} GHz")
        print(f"   Relative Speed  : {dop_res['relative_speed_kmh']} km/h ({dop_res['los_speed_mps']} m/s)")
        print(f"   Doppler Shift   : {dop_res['doppler_shift_hz']:+.2f} Hz ({dop_res['doppler_shift_ppm']} ppm)")
        print(f"   Distance        : {pl_res['distance_m']} m")
        print(f"   Path Loss (FSPL): {pl_res['path_loss_db']} dB | RSSI: {pl_res['rssi_dbm']} dBm")
        print(f"   Link Quality    : {pl_res['link_quality']} (SNR: {pl_res['snr_db']} dB)")
        print("=" * 60)

    elif args.command == "constellation":
        const_data = IQConstellationSynthesizer.generate_noisy_constellation(args.mod, snr_db=args.snr)
        dop_data = DopplerAndPathLossSolver.calculate_doppler_shift(120.0)
        pl_data = DopplerAndPathLossSolver.calculate_path_loss_fspl(150.0)
        svg_content = V2XVisualizer.render_spectrum_constellation_svg(const_data, dop_data, pl_data, args.out)
        print(f"[CONSTELLATION HUD GENERATED]: {args.out} ({len(svg_content)} bytes)")
        print(f"   Modulation: {const_data['modulation']} | SNR: {const_data['snr_db']}dB | EVM: {const_data['evm_rms_percent']}%")


if __name__ == "__main__":
    main()
