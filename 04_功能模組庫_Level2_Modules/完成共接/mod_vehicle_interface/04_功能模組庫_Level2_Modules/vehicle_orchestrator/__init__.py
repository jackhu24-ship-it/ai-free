# -*- coding: utf-8 -*-
"""
PHANToM Grid :: 第十三站 車載雙總線中樞調度器 (vehicle_orchestrator)
"""
from .vehicle_orchestrator_spec import (
    MAX_DISPATCH_LATENCY_MS,
    MAX_TIME_DELTA_NS,
    MAX_FTTI_TIMEOUT_MS,
    NOMINAL_TIME_DELTA_NS,
)
from .vehicle_orchestrator_runner import (
    VehicleOrchestrator,
    CrossBusFrameContainer,
)

__all__ = [
    "MAX_DISPATCH_LATENCY_MS",
    "MAX_TIME_DELTA_NS",
    "MAX_FTTI_TIMEOUT_MS",
    "NOMINAL_TIME_DELTA_NS",
    "VehicleOrchestrator",
    "CrossBusFrameContainer",
]
