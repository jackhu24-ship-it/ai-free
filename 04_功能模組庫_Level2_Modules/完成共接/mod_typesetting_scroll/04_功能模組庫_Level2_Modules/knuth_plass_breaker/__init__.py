# -*- coding: utf-8 -*-
"""
PHANToM Grid :: 文書排版天卷 - Level 2 核心功能模組: Knuth-Plass 全域動態規劃斷行引擎
"""

from .breaker_spec import (
    BoxItem,
    GlueItem,
    PenaltyItem,
    TypesettingItem,
    BreakpointNode,
    LineSegmentLayout,
    BreakerRequest,
    BreakerResponse,
    LINE_WIDTH_PT,
    MIN_LINE_WIDTH_PT,
    MAX_LINE_WIDTH_PT,
    TOLERANCE_RATIO,
    RIGID_DAMPING_FACTOR,
    INFINITE_PENALTY,
    VRAM_HARD_CEILING_GB,
    CJK_CHAR_WIDTH,
    LATIN_AVG_CHAR_WIDTH
)
from .breaker_runner import KnuthPlassBreaker

__all__ = [
    "BoxItem",
    "GlueItem",
    "PenaltyItem",
    "TypesettingItem",
    "BreakpointNode",
    "LineSegmentLayout",
    "BreakerRequest",
    "BreakerResponse",
    "KnuthPlassBreaker",
    "LINE_WIDTH_PT",
    "MIN_LINE_WIDTH_PT",
    "MAX_LINE_WIDTH_PT",
    "TOLERANCE_RATIO",
    "RIGID_DAMPING_FACTOR",
    "INFINITE_PENALTY",
    "VRAM_HARD_CEILING_GB",
    "CJK_CHAR_WIDTH",
    "LATIN_AVG_CHAR_WIDTH"
]
