# -*- coding: utf-8 -*-
"""
PHANToM Grid :: Level 2 軌道 B: 接插件排版與縮放規格契約 (pinout_spec.py)
模組代號: PG-MOD-CAD-01-PINOUT-SPEC
依據 SPEC_CAD_PINOUT_ENGINE 四圖一表技術白皮書定義幾何常數、數據契約與 4 大擴充 Hook
Standard: ISO 26262 ASIL-D / AutoCAD 2021 COM Automation
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Tuple

# =============================================================================
# 一、表一防禦邊界常數定義 (Gate & Geometric Constants)
# =============================================================================
SELECTION_ENTITY_MAX_COUNT: int = 2000      # 單次選集圖元上限 (防止全選圖面崩潰)
PIN_LABEL_SEARCH_RADIUS_MM: float = 5.0     # 引腳周圍文字搜尋標稱半徑 (<= 5.0mm)
PIN_LABEL_SEARCH_RADIUS_MAX_MM: float = 8.0 # 引腳標籤搜尋臨界半徑 (> 8.0mm 判定失聯)
MIN_SCALE_FACTOR: float = 0.05              # 最小等比縮放係數 (防過度縮小吃字)
TABLE_CELL_SAFE_MARGIN_MM: float = 2.0      # 表格單元格安全內縮邊距
ZDR_BYTE_CLEANSE_ROUNDS: int = 2            # ZDR 記憶體物理覆寫輪數 (0xAA -> 0x00)
RIGID_DAMPING_FACTOR: float = 1.35          # 1.35x 剛性幾何阻尼修復因子

# 預設空腳 (NC / 未使用) 判定匹配關鍵詞
DEFAULT_EMPTY_KEYWORDS: List[str] = [
    "NC",
    "N/A",
    "RESERVED",
    "DNU",
    "UNUSED",
    "NOT CONNECTED",
    "空置",
    "空腳",
    "預留",
    "NONE",
    "NULL"
]

# ACI 工規圖層標準色彩配置 (AutoCAD Color Index)
ACI_LAYERS = {
    "0_Contour": {"color": 7, "name": "0_Contour"},     # 白色/黑色 外框
    "0_Pins": {"color": 3, "name": "0_Pins"},           # 綠色 引腳
    "0_Harness": {"color": 4, "name": "0_Harness"},     # 青色 導線
    "0_Text": {"color": 2, "name": "0_Text"},           # 黃色 標籤文字
    "0_Table": {"color": 6, "name": "0_Table"},         # 洋紅 定義表格
}


# =============================================================================
# 二、核心數據實體契約 (Data Contracts & Dataclasses)
# =============================================================================
@dataclass(frozen=True)
class PinEntity:
    """單一引腳圖元幾何與狀態契約"""
    handle: str
    center_x: float
    center_y: float
    radius: float
    label: Optional[str] = None
    is_active: bool = False

    @property
    def is_empty_nc(self) -> bool:
        """
        空腳 (NC / 未使用) 判定門禁：
        無文字標籤、空字串、或命中 NC/UNUSED 關鍵詞即判定為空腳 (100% 物理排除)
        """
        if not self.label or self.label.strip() == "":
            return True
        clean_tag = self.label.strip().upper()
        if clean_tag in DEFAULT_EMPTY_KEYWORDS:
            return True
        return False


@dataclass
class ConnectorGeometryCluster:
    """整顆接插件幾何選集群組"""
    cluster_id: str
    pins: List[PinEntity] = field(default_factory=list)
    boundary_min: Tuple[float, float] = (0.0, 0.0)
    boundary_max: Tuple[float, float] = (0.0, 0.0)

    def filter_active_pins(self) -> List[PinEntity]:
        """過濾出有標籤的有效引腳集合"""
        return [p for p in self.pins if not p.is_empty_nc]

    def filter_empty_pins(self) -> List[PinEntity]:
        """過濾出未標註或標註 NC 之空腳集合"""
        return [p for p in self.pins if p.is_empty_nc]


@dataclass
class PinoutMatrixResult:
    """端到端排版與治理驗收收執契約"""
    total_pins_scanned: int
    active_pins_count: int
    empty_pins_dropped: int
    scale_applied: float
    target_table_coords: Tuple[float, float]
    zdr_leak_bytes: int
    receipt_hash: str


# =============================================================================
# 三、4 大開放式動態擴充插槽協議 (Extension Hook Protocols)
# =============================================================================

# Hook 1: 選集前處理過濾插件 (支援黑名單、白名單或圖層預篩)
PreScanHook = Callable[[List[Dict[str, Any]]], List[Dict[str, Any]]]

# Hook 2: 自訂引腳評估插件 (支援方形焊盤、貼片、矩形插孔等異形幾何)
CustomPinEvaluator = Callable[[Dict[str, Any], List[Dict[str, Any]]], Optional[PinEntity]]

# Hook 3: 排版幾何後處理插件 (支援導線防干涉避障、追加尺寸標註)
PostTransformHook = Callable[[List[Dict[str, Any]], Tuple[float, float]], List[Dict[str, Any]]]

# Hook 4: 報表與多模態導出外掛 (支援 ERP/MES 工單、CSV、Excel 與 BOM 簽呈)
BOMExportPlugin = Callable[[PinoutMatrixResult, List[Dict[str, Any]]], Dict[str, Any]]