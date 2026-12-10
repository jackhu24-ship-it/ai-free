# -*- coding: utf-8 -*-
"""
PHANToM Grid :: Level 2 軌道 B: 分散式 PTP 時鐘同步協定規格 (ptp_spec.py)
模組代號: PG-MOD-11-PTP-SPEC
依據 SPEC_11 四圖一表技術白皮書定義臨界常數與資料契約
"""
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional

# 臨界邊界常數定義 (Threshold Constants)
MAX_INGRESS_LATENCY_MS: float = 0.50        # 時間戳報文接收延遲上限 <= 0.50 ms (超標丟幀)
NOMINAL_INGRESS_LATENCY_MS: float = 0.10    # 標稱時間戳接收延遲 <= 0.10 ms
MAX_VRAM_GIB: float = 50.0                  # 全域顯存硬紅線 (> 50.0 GiB 立即熔斷)
VRAM_WARN_GIB: float = 45.0                 # 顯存軟預警水位 (啟動記憶體非同步回收)
NOMINAL_SKEW_THRESHOLD_MS: float = 0.50     # 標稱時鐘偏差門檻 skew <= 0.50 ms (PTP_LOCKED, 1.0x)
DAMPED_SKEW_THRESHOLD_MS: float = 2.00      # 臨界時鐘漂移門檻 0.50ms < skew <= 2.00ms (1.35x 剛性阻尼拉回)
RIGID_DAMPING_FACTOR: float = 1.35          # 1.35x 剛性頻率衰減阻尼微調
MAX_CONSECUTIVE_BREACHES: int = 3           # 連續漂移超標上限 (觸發 CLOCK_FREEZE 抱閘)
MAX_SLEW_RATE_PPM: float = 500.0            # 單次調節步進上限 <= 500 ppm
PTP_TIMEOUT_MS: float = 10.0                # 報文逾時上限 <= 10.0 ms

class PtpFrameCorruptError(Exception):
    """PTP 報文校驗碼損毀或位元翻轉異常"""
    pass

class PtpIngressTimeoutError(Exception):
    """PTP 時間戳接收逾時異常 (> 0.50 ms)"""
    pass

class ClockVRAMMeltdownException(Exception):
    """時鐘快取顯存水位超標熔斷異常 (> 50.0 GiB)"""
    pass

class ClockFreezeException(Exception):
    """連續 3 週期時鐘失步觸發 CLOCK_FREEZE 抱閘異常"""
    pass

@dataclass
class PtpTimestampPacket:
    """IEEE 1588v2 精準時間戳四元組報文"""
    packet_id: int
    t1_ns: int                              # Master 發送 Sync 時間戳
    t2_ns: int                              # Slave 接收 Sync 時間戳
    t3_ns: int                              # Slave 發送 Delay_Req 時間戳
    t4_ns: int                              # Master 接收 Delay_Req 時間戳
    ingress_latency_ms: float = 0.05
    crc64_checksum: int = 0xAA55AA55
    expected_crc64: int = 0xAA55AA55

@dataclass
class PtpSyncOutput:
    """PTP 時鐘對齊輸出契約"""
    packet_id: int
    status: str                             # "PTP_LOCKED", "DAMPED_SLEW", "CLOCK_FREEZE", "PACKET_DROPPED", "MELTDOWN"
    action: str                             # "NOMINAL_DISPATCH", "RIGID_SLEW_PULLBACK", "FREEZE_MONOTONIC_FALLBACK", "DROP_RESIDUAL", "CIRCUIT_TRIP"
    clock_skew_ms: float
    one_way_delay_ms: float
    damping_scalar: float                   # 1.0, 1.35
    ptp_locked: bool
    zdr_verified: bool
    worm_receipt_id: str
    sha256_seal: str
    error_message: Optional[str] = None
