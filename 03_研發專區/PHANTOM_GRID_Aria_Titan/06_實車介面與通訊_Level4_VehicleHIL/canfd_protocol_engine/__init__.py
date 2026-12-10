# -*- coding: utf-8 -*-
"""
PHANToM Grid :: 第十二站 車規級實車介面 (canfd_protocol_engine)
"""
from .canfd_spec import (
    CanFdFrame,
    CANFD_MAX_PAYLOAD_BYTES,
    CANFD_BUS_LOAD_CRITICAL,
    GPTP_MAX_OFFSET_NS,
    ASIL_D_FTTI_MAX_MS,
    ZDR_TARGET_REMAINING_MB,
    CanFdIngressException,
    MeltdownTripException,
    ZdrLeakException,
)
from .canfd_runner import CanFdProtocolRunner, StagingPayloadContainer

__all__ = [
    "CanFdFrame",
    "CANFD_MAX_PAYLOAD_BYTES",
    "CANFD_BUS_LOAD_CRITICAL",
    "GPTP_MAX_OFFSET_NS",
    "ASIL_D_FTTI_MAX_MS",
    "ZDR_TARGET_REMAINING_MB",
    "CanFdIngressException",
    "MeltdownTripException",
    "ZdrLeakException",
    "CanFdProtocolRunner",
    "StagingPayloadContainer",
]
