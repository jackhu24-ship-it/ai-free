# -*- coding: utf-8 -*-
"""
PHANToM Grid :: AutoCAD Pinout Engine (PG-MOD-CAD-01-PINOUT)
母體通用單件工具模組專區 - 接插件排版與縮放引擎
"""

from .pinout_spec import (
    BoundingBox,
    PinContract,
    PlacedPinEntity,
    LayoutGeometryResult,
    PinoutRequest,
    PinoutResponse,
    PreFilterHook,
    ScaleStrategyHook,
    LayoutEngineHook,
    PostExportHook,
    MIN_PIN_PITCH_MM,
    PIN_RADIUS_MM,
    PIN_LEADOUT_LEN_MM,
    TEXT_HEIGHT_MM,
    VRAM_HARD_CEILING_GB,
    RIGID_DAMPING_FACTOR,
    DEFAULT_EMPTY_KEYWORDS,
    ACI_LAYERS
)
from .pinout_runner import (
    PinoutRunner,
    DefaultPreFilterHook,
    DefaultScaleStrategyHook,
    DefaultLayoutEngineHook,
    DefaultPostExportHook
)

__all__ = [
    "BoundingBox",
    "PinContract",
    "PlacedPinEntity",
    "LayoutGeometryResult",
    "PinoutRequest",
    "PinoutResponse",
    "PreFilterHook",
    "ScaleStrategyHook",
    "LayoutEngineHook",
    "PostExportHook",
    "PinoutRunner",
    "DefaultPreFilterHook",
    "DefaultScaleStrategyHook",
    "DefaultLayoutEngineHook",
    "DefaultPostExportHook",
    "MIN_PIN_PITCH_MM",
    "PIN_RADIUS_MM",
    "PIN_LEADOUT_LEN_MM",
    "TEXT_HEIGHT_MM",
    "VRAM_HARD_CEILING_GB",
    "RIGID_DAMPING_FACTOR",
    "DEFAULT_EMPTY_KEYWORDS",
    "ACI_LAYERS"
]
