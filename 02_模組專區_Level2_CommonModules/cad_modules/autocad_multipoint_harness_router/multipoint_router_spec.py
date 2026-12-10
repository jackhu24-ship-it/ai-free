# -*- coding: utf-8 -*-
"""
PHANToM Grid :: PG-MOD-CAD-02 (autocad_multipoint_harness_router)
Step 2 軌道 B: 契約規格、資料結構、硬邊界常數 (multipoint_router_spec.py)
遵循 SPEC_CAD_MULTIPOINT_ROUTER.md 臨界邊界矩陣
Standard: ISO 26262 ASIL-D / AutoCAD 2021 COM Automation
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Tuple

# ---------------------------------------------------------------------------
# 硬邊界數值常數定義 (SSOT)
# ---------------------------------------------------------------------------
MAX_SELECTION_ENTITIES: int = 2000            # 圖元數量上限 (超標硬熔斷)
PIN_TEXT_BIND_RADIUS_MM: float = 5.0          # 文字標籤搜索鄰域半徑 (mm)
WIRE_MIN_SPACING_MM: float = 1.5              # 導線安全間距 (mm)
CELL_INNER_MARGIN_MM: float = 2.0             # 單元格內縮安全邊距 (mm)
MIN_SCALE_FACTOR: float = 0.05                # 幾何等比縮放安全下限 (防縮小為0)
MAX_SCALE_FACTOR: float = 1.0                 # 幾何等比縮放安全上限
DAMPING_FACTOR_AVOIDANCE: float = 1.35        # 避障轉折剛性幾何阻尼因子
DEFAULT_EMPTY_KEYWORDS: List[str] = ["NC", "NULL", "EMPTY", "VOID"]


@dataclass
class TargetCellSpec:
    """目標小格子規格定義"""
    cell_id: str
    origin_x: float
    origin_y: float
    width: float
    height: float


@dataclass
class PinEntity:
    """引腳圖元定義"""
    pin_id: str
    x: float
    y: float
    radius: float = 1.5
    net_label: Optional[str] = None
    handle: Optional[str] = None


@dataclass
class WireSegment:
    """正交導線線段"""
    start_pt: Tuple[float, float]
    end_pt: Tuple[float, float]
    net_id: str


@dataclass
class RouterPipelineResult:
    """連連看與填格總裝成果契約"""
    status: str
    net_count: int
    dropped_empty_pins_count: int
    routed_wires_count: int
    applied_scale_factor: float
    cell_target_origin: Tuple[float, float]
    residual_mb: float
    receipt_hash: str
    active_pins_count: int = 0
    wires: List[WireSegment] = field(default_factory=list)
