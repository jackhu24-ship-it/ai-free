"""50GB 顯存硬熔斷閥。"""

VRAM_LIMIT_GB = 50.0


class CircuitBreakerTripped(Exception):
    pass


def check_vram(used_gb: float, limit_gb: float = VRAM_LIMIT_GB) -> bool:
    """超過上限即熔斷（拋例外）；否則回傳 True。"""
    if used_gb < 0:
        raise ValueError("used_gb must be >= 0")
    if used_gb > limit_gb:
        raise CircuitBreakerTripped(f"VRAM {used_gb:.2f}GB > {limit_gb:.2f}GB")
    return True
