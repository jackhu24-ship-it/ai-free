# -*- coding: utf-8 -*-
"""PG-MOD-12-HAL :: 邊緣自適應控制器與奇異值阻尼 HAL"""
from .hal_spec import (
    HalControlFrame,
    HalControlOutput,
    NumericalSingularityError,
    HalCommandTimeoutError,
    HalVRAMMeltdownException,
    HalLockdownException,
    NOMINAL_SIGMA_THRESHOLD,
    CRITICAL_SIGMA_THRESHOLD,
    RIGID_DAMPING_FACTOR,
    MAX_TORQUE_NM
)
from .hal_runner import EdgeAdaptiveControllerRunner

__all__ = [
    "HalControlFrame",
    "HalControlOutput",
    "NumericalSingularityError",
    "HalCommandTimeoutError",
    "HalVRAMMeltdownException",
    "HalLockdownException",
    "EdgeAdaptiveControllerRunner",
    "NOMINAL_SIGMA_THRESHOLD",
    "CRITICAL_SIGMA_THRESHOLD",
    "RIGID_DAMPING_FACTOR",
    "MAX_TORQUE_NM"
]
