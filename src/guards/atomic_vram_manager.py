"""
AtomicVRAMManager: 50GB Hard Ceiling Double-Protection Hardware Guard
Path: src/guards/atomic_vram_manager.py
Spec: Hard safety ceiling <= 50.0 GB. Rejects tasks requesting > 50GB or over-allocating,
preventing CUDA OOM. Implements context manager with atomic reservation & refund.
"""

from contextlib import contextmanager
import threading
from typing import Generator, Optional


class AtomicVRAMManager:
    """
    Atomic VRAM Allocation & Double Protection Guard.
    Enforces a strict 50.0 GB threshold for multi-task GPU safety.
    """
    MAX_CAPACITY_GB: float = 50.0
    _reserved_gb: float = 0.0
    _lock = threading.Lock()

    @classmethod
    def get_reserved_gb(cls) -> float:
        with cls._lock:
            return cls._reserved_gb

    @classmethod
    def reset_reserved(cls) -> None:
        with cls._lock:
            cls._reserved_gb = 0.0

    @classmethod
    @contextmanager
    def reserve_and_guard(
        cls, estimated_task_vram_gb: float = 12.0
    ) -> Generator[float, None, None]:
        """
        Context manager that atomically checks VRAM headroom, reserves quota,
        and guarantees clean refund upon exit.
        Raises ResourceWarning or ValueError if headroom exceeds 50.0 GB.
        """
        vram_needed = float(estimated_task_vram_gb)

        with cls._lock:
            if vram_needed > cls.MAX_CAPACITY_GB:
                raise ResourceWarning(
                    f"預約顯存超標！請求 {vram_needed:.1f} GB 超過硬性上限 {cls.MAX_CAPACITY_GB:.1f} GB 警戒線，觸發熔斷排隊！"
                )

            projected_usage = cls._reserved_gb + vram_needed
            if projected_usage > cls.MAX_CAPACITY_GB:
                raise ResourceWarning(
                    f"預約顯存超標！當前已預約 {cls._reserved_gb:.1f} GB + 請求 {vram_needed:.1f} GB > {cls.MAX_CAPACITY_GB:.1f} GB，阻斷並退避！"
                )

            cls._reserved_gb += vram_needed

        try:
            yield cls._reserved_gb
        finally:
            with cls._lock:
                cls._reserved_gb = max(0.0, cls._reserved_gb - vram_needed)
