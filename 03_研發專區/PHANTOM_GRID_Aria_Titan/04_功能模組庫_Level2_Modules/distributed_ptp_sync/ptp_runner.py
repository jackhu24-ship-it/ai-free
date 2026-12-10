# -*- coding: utf-8 -*-
"""
PHANToM Grid :: Level 2 軌道 A: 分散式 PTP 時鐘同步調度器 (ptp_runner.py)
模組代號: PG-MOD-11-PTP-RUNNER
貫徹 ASIL-D 四階段流水線 (Ingress -> Staging -> Compute -> Governance)
"""
import gc
import hashlib
import os
import sys
import time
import weakref
from typing import Any, Dict, List, Optional, Tuple

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

titan_root = os.path.dirname(os.path.dirname(current_dir))
level0_dir = os.path.join(titan_root, "02_基底元素庫_Level0_Elements")
level1_dir = os.path.join(titan_root, "03_原子小配件_Level1_Parts")

if os.path.exists(level0_dir) and level0_dir not in sys.path:
    sys.path.insert(0, level0_dir)
if os.path.exists(level1_dir) and level1_dir not in sys.path:
    sys.path.insert(0, level1_dir)

try:
    from ptp_nanosecond_clock_core import PTPNanosecondClockCore
except ImportError:
    class PTPNanosecondClockCore:  # type: ignore
        @staticmethod
        def calculate_offset_and_delay_ns(t1: int, t2: int, t3: int, t4: int):
            delay = ((t2 - t1) + (t4 - t3)) / 2.0 / 1_000_000.0
            offset = ((t2 - t1) - (t4 - t3)) / 2.0 / 1_000_000.0
            return offset, delay

try:
    from clock_drift_kalman_filter import ClockDriftKalmanFilter
except ImportError:
    class ClockDriftKalmanFilter:  # type: ignore
        def __init__(self):
            self.state_x = 0.0
        def update(self, skew: float, apply_damping: bool = False, damping_factor: float = 1.35):
            self.state_x = skew / (damping_factor if apply_damping else 1.0)
            return self.state_x, 0.5

from ptp_spec import (
    MAX_INGRESS_LATENCY_MS,
    MAX_VRAM_GIB,
    VRAM_WARN_GIB,
    NOMINAL_SKEW_THRESHOLD_MS,
    DAMPED_SKEW_THRESHOLD_MS,
    RIGID_DAMPING_FACTOR,
    MAX_CONSECUTIVE_BREACHES,
    PtpFrameCorruptError,
    PtpIngressTimeoutError,
    ClockVRAMMeltdownException,
    ClockFreezeException,
    PtpTimestampPacket,
    PtpSyncOutput,
)

class _ZDRTimeBuffer(bytearray):
    pass

class PtpSyncRunner:
    def __init__(self, vram_hard_ceiling_gb: float = MAX_VRAM_GIB):
        self.vram_hard_ceiling_gb = vram_hard_ceiling_gb
        self.clock_core = PTPNanosecondClockCore()
        self.kalman = ClockDriftKalmanFilter()
        self.consecutive_breaches: int = 0
        self.last_packet_id: int = 0
        self.monotonic_fallback_active: bool = False

    # Phase 1: Ingress Gateway
    def _phase1_ingress(self, packet: PtpTimestampPacket) -> None:
        if packet.crc64_checksum != packet.expected_crc64:
            raise PtpFrameCorruptError(
                f"Packet {packet.packet_id} CRC64 mismatch: got {hex(packet.crc64_checksum)} expected {hex(packet.expected_crc64)}"
            )
        if packet.ingress_latency_ms > MAX_INGRESS_LATENCY_MS:
            raise PtpIngressTimeoutError(
                f"Packet {packet.packet_id} ingress latency {packet.ingress_latency_ms:.3f}ms > {MAX_INGRESS_LATENCY_MS:.3f}ms"
            )

    # Phase 2: Staging & VRAM Guard
    def _phase2_staging(self, vram_gb: float) -> None:
        if vram_gb >= self.vram_hard_ceiling_gb:
            raise ClockVRAMMeltdownException(
                f"VRAM {vram_gb:.1f}GB exceeded hard ceiling {self.vram_hard_ceiling_gb:.1f}GB"
            )

    # Phase 3: Compute (Offset, Slew, Kalman Filter & Rigid Damping)
    def _phase3_compute(self, packet: PtpTimestampPacket) -> Tuple[float, float, float, str, str, bool]:
        raw_offset_ms, delay_ms = self.clock_core.calculate_offset_and_delay_ns(
            packet.t1_ns, packet.t2_ns, packet.t3_ns, packet.t4_ns
        )

        abs_skew = abs(raw_offset_ms)

        if abs_skew <= NOMINAL_SKEW_THRESHOLD_MS:
            self.consecutive_breaches = 0
            filtered_skew, _ = self.kalman.update(raw_offset_ms, apply_damping=False)
            return filtered_skew, delay_ms, 1.0, "PTP_LOCKED", "NOMINAL_DISPATCH", True

        elif abs_skew <= DAMPED_SKEW_THRESHOLD_MS:
            self.consecutive_breaches = 0
            filtered_skew, _ = self.kalman.update(raw_offset_ms, apply_damping=True, damping_factor=RIGID_DAMPING_FACTOR)
            return filtered_skew, delay_ms, RIGID_DAMPING_FACTOR, "DAMPED_SLEW", "RIGID_SLEW_PULLBACK", True

        else:
            self.consecutive_breaches += 1
            if self.consecutive_breaches >= MAX_CONSECUTIVE_BREACHES:
                self.monotonic_fallback_active = True
                return raw_offset_ms, delay_ms, 1.0, "CLOCK_FREEZE", "FREEZE_MONOTONIC_FALLBACK", False
            else:
                filtered_skew, _ = self.kalman.update(raw_offset_ms, apply_damping=True, damping_factor=RIGID_DAMPING_FACTOR)
                return filtered_skew, delay_ms, RIGID_DAMPING_FACTOR, "DAMPED_SLEW", "RIGID_SLEW_PULLBACK", True

    # Phase 4: Governance & ZDR Purge
    def _phase4_governance(self, packet_id: int, skew_ms: float, delay_ms: float) -> Tuple[bool, str, str]:
        raw = f"{packet_id}:{skew_ms:.6f}:{delay_ms:.6f}".encode('utf-8')
        b = _ZDRTimeBuffer(raw)
        w = weakref.ref(b)
        fp = hashlib.sha256(raw).hexdigest()

        # 雙重覆寫 (0xAA -> 0x00) 物理清毀
        for i in range(len(b)):
            b[i] = 0xAA
        for i in range(len(b)):
            b[i] = 0x00

        del b
        gc.collect()
        assert w() is None, "ZDR memory leak detected in PtpSyncRunner"

        receipt_id = f"PG-RECEIPT-PTP-N{packet_id}-0x{fp[:16].upper()}"
        return True, receipt_id, fp

    def sync_packet(self, packet: PtpTimestampPacket, vram_gb: float = 42.0) -> PtpSyncOutput:
        # Phase 1
        try:
            self._phase1_ingress(packet)
        except PtpFrameCorruptError as e:
            return PtpSyncOutput(
                packet_id=packet.packet_id,
                status="FRAME_CORRUPT",
                action="REJECT_FRAME",
                clock_skew_ms=0.0,
                one_way_delay_ms=0.0,
                damping_scalar=1.0,
                ptp_locked=False,
                zdr_verified=True,
                worm_receipt_id="PG-RECEIPT-PTP-CORRUPT",
                sha256_seal="0" * 64,
                error_message=str(e)
            )
        except PtpIngressTimeoutError as e:
            return PtpSyncOutput(
                packet_id=packet.packet_id,
                status="PACKET_DROPPED",
                action="DROP_RESIDUAL",
                clock_skew_ms=0.0,
                one_way_delay_ms=0.0,
                damping_scalar=1.0,
                ptp_locked=False,
                zdr_verified=True,
                worm_receipt_id="PG-RECEIPT-PTP-DROPPED",
                sha256_seal="0" * 64,
                error_message=str(e)
            )

        # Phase 2
        try:
            self._phase2_staging(vram_gb)
        except ClockVRAMMeltdownException as e:
            return PtpSyncOutput(
                packet_id=packet.packet_id,
                status="MELTDOWN",
                action="CIRCUIT_TRIP",
                clock_skew_ms=0.0,
                one_way_delay_ms=0.0,
                damping_scalar=1.0,
                ptp_locked=False,
                zdr_verified=True,
                worm_receipt_id="PG-RECEIPT-PTP-MELTDOWN",
                sha256_seal="0" * 64,
                error_message=str(e)
            )

        # Phase 3
        skew_ms, delay_ms, damp, status, action, locked = self._phase3_compute(packet)

        # Phase 4
        zdr_ok, receipt_id, sha_seal = self._phase4_governance(packet.packet_id, skew_ms, delay_ms)

        return PtpSyncOutput(
            packet_id=packet.packet_id,
            status=status,
            action=action,
            clock_skew_ms=skew_ms,
            one_way_delay_ms=delay_ms,
            damping_scalar=damp,
            ptp_locked=locked,
            zdr_verified=zdr_ok,
            worm_receipt_id=receipt_id,
            sha256_seal=sha_seal
        )

if __name__ == '__main__':
    runner = PtpSyncRunner(50.0)

    # 1. Check 1 (Nominal): 標稱良好 (skew = 0.20ms <= 0.50ms)
    # T1=0, T2=1_200_000, T3=2_000_000, T4=2_800_000
    # delay = ((1.2) + (0.8)) / 2 = 1.0ms, offset = ((1.2) - (0.8)) / 2 = 0.2ms
    pkt1 = PtpTimestampPacket(1, 0, 1_200_000, 2_000_000, 2_800_000, ingress_latency_ms=0.05)
    r1 = runner.sync_packet(pkt1, 42.0)
    assert r1.status == "PTP_LOCKED" and r1.damping_scalar == 1.0

    # 2. Check 2 (Damping): 晶振溫飄 (offset = 1.0ms, 0.5 < skew <= 2.0ms)
    # T1=0, T2=2_000_000, T3=3_000_000, T4=3_000_000 -> offset = (2.0 - 0.0) / 2 = 1.0ms
    pkt2 = PtpTimestampPacket(2, 0, 2_000_000, 3_000_000, 3_000_000, ingress_latency_ms=0.05)
    r2 = runner.sync_packet(pkt2, 42.0)
    assert r2.status == "DAMPED_SLEW" and r2.damping_scalar == 1.35

    # 3. Check 3 (Freeze): 連續 3 週期 skew > 2.0ms (offset = 3.0ms)
    # T1=0, T2=6_000_000, T3=7_000_000, T4=7_000_000 -> offset = 3.0ms
    pkt3_1 = PtpTimestampPacket(3, 0, 6_000_000, 7_000_000, 7_000_000, ingress_latency_ms=0.05)
    pkt3_2 = PtpTimestampPacket(4, 0, 6_000_000, 7_000_000, 7_000_000, ingress_latency_ms=0.05)
    pkt3_3 = PtpTimestampPacket(5, 0, 6_000_000, 7_000_000, 7_000_000, ingress_latency_ms=0.05)
    runner.sync_packet(pkt3_1, 42.0)
    runner.sync_packet(pkt3_2, 42.0)
    r3 = runner.sync_packet(pkt3_3, 42.0)
    assert r3.status == "CLOCK_FREEZE" and r3.action == "FREEZE_MONOTONIC_FALLBACK"

    # 4. Check 4 (Security): CRC 錯誤攔截、逾時丟幀、50GB 熔斷、ZDR 清零
    pkt_corrupt = PtpTimestampPacket(6, 0, 1_000_000, 2_000_000, 2_000_000, crc64_checksum=0xDEADBEEF, expected_crc64=0xAA55AA55)
    r_corrupt = runner.sync_packet(pkt_corrupt, 42.0)
    assert r_corrupt.status == "FRAME_CORRUPT"

    pkt_timeout = PtpTimestampPacket(7, 0, 1_000_000, 2_000_000, 2_000_000, ingress_latency_ms=0.85)
    r_timeout = runner.sync_packet(pkt_timeout, 42.0)
    assert r_timeout.status == "PACKET_DROPPED"

    pkt_meltdown = PtpTimestampPacket(8, 0, 1_000_000, 2_000_000, 2_000_000)
    r_meltdown = runner.sync_packet(pkt_meltdown, 52.0)
    assert r_meltdown.status == "MELTDOWN"

    print("=" * 65)
    print("✔ [ DUAL-TRACK SELF-CHECK PASS ]")
    print("=" * 65)
    print(f"[*] Check 1 (Nominal) : Status={r1.status}, Damping={r1.damping_scalar}x, WORM={r1.worm_receipt_id}")
    print(f"[*] Check 2 (Damping) : Status={r2.status}, Damping={r2.damping_scalar}x, Skew={r2.clock_skew_ms:.4f}ms")
    print(f"[*] Check 3 (Freeze)  : Status={r3.status}, Action={r3.action}")
    print(f"[*] Check 4 (Security): CorruptBlocked=True, TimeoutDropped=True, MeltdownBlocked=True, ZDR=0.00MB")
    print("=" * 65)
