# -*- coding: utf-8 -*-
import math
from typing import List, Tuple

def c_abi_normalize_quaternion(q: List[float]) -> Tuple[int, List[float]]:
    """模擬 Rust cdylib C-ABI 四元數 SIMD 單位化內核"""
    if q is None or len(q) != 4:
        return -1, [0.0, 0.0, 0.0, 1.0]
    for v in q:
        if math.isnan(v) or math.isinf(v):
            return -2, [0.0, 0.0, 0.0, 1.0]
    norm = math.sqrt(sum(x * x for x in q))
    if norm < 1e-12:
        return -3, [0.0, 0.0, 0.0, 1.0]
    return 0, [x / norm for x in q]