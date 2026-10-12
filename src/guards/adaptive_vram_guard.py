"""
AdaptiveVRAMGuard: Dynamic Hardware-Adaptive VRAM Guard Sentinel
Path: src/guards/adaptive_vram_guard.py
Spec: Automatically probes GPU hardware total memory (RTX 4090: 24GB, RTX 6000: 48GB,
A100/H100: 80GB, H200: 141GB). Computes dynamic safety ceiling (safety_ratio=0.82)
and ensures minimum headroom (4.0 GB). Automatically recovers memory cache before tripping.
Zero-Dependency Native Fallback + PyTorch CUDA Probing.
"""

from typing import Any, Dict, Optional, Tuple

try:
    import torch
    HAS_TORCH = True
except ImportError:
    torch = None
    HAS_TORCH = False


class AdaptiveVRAMGuard:
    """
    Dynamic Hardware-Adaptive VRAM Guard Sentinel.
    - Automatically probes device physical VRAM capacity.
    - Dynamically calculates the safety threshold (auto adapts to 24GB, 48GB, 80GB, 141GB).
    - Supports multi-GPU indexing (device_id).
    - Dual dynamic constraint: min(total * safety_ratio, total - min_headroom_gb).
    """

    def __init__(
        self,
        device_id: int = 0,
        safety_ratio: float = 0.82,
        min_headroom_gb: float = 4.0,
        mock_total_gb: Optional[float] = None
    ) -> None:
        self.device_id = device_id
        self.safety_ratio = float(safety_ratio)
        self.min_headroom_gb = float(min_headroom_gb)

        self.is_cuda = HAS_TORCH and torch.cuda.is_available()
        self.device_name = "CPU / Virtual Host"
        self.total_vram_gb: float = 0.0
        self.threshold_gb: float = 0.0
        self.threshold_bytes: int = 0

        self._auto_calibrate(mock_total_gb=mock_total_gb)

    def _auto_calibrate(self, mock_total_gb: Optional[float] = None) -> None:
        """
        Probes hardware specs and sets dynamic ceiling.
        """
        if mock_total_gb is not None:
            self.total_vram_gb = float(mock_total_gb)
            self.device_name = f"Mocked Hardware ({self.total_vram_gb:.1f} GB)"
        elif self.is_cuda:
            props = torch.cuda.get_device_properties(self.device_id)
            self.device_name = props.name
            self.total_vram_gb = props.total_memory / (1024 ** 3)
        else:
            # Fallback CPU default allocation limit (e.g. 32.0 GB host memory)
            self.total_vram_gb = 32.0
            self.device_name = "Host RAM Default Profile (32 GB)"

        # Formula: min(Total * safety_ratio, Total - min_headroom)
        ratio_limit = self.total_vram_gb * self.safety_ratio
        headroom_limit = max(0.0, self.total_vram_gb - self.min_headroom_gb)
        self.threshold_gb = round(min(ratio_limit, headroom_limit), 2)
        self.threshold_bytes = int(self.threshold_gb * (1024 ** 3))

    def get_hardware_status(self) -> Dict[str, Any]:
        return {
            "device_name": self.device_name,
            "total_vram_gb": round(self.total_vram_gb, 2),
            "threshold_gb": self.threshold_gb,
            "buffer_headroom_gb": round(self.total_vram_gb - self.threshold_gb, 2),
            "safety_ratio": self.safety_ratio,
            "is_cuda": self.is_cuda
        }

    def check(self, simulated_used_bytes: Optional[int] = None) -> bool:
        """
        Real-time VRAM check. Recovers cache before raising if usage exceeds ceiling.
        """
        if simulated_used_bytes is not None:
            current_peak = simulated_used_bytes
        elif self.is_cuda:
            allocated = torch.cuda.memory_allocated(self.device_id)
            reserved = torch.cuda.memory_reserved(self.device_id)
            current_peak = max(allocated, reserved)
        else:
            return True

        if current_peak > self.threshold_bytes:
            if self.is_cuda:
                torch.cuda.empty_cache()
                allocated = torch.cuda.memory_allocated(self.device_id)
                reserved = torch.cuda.memory_reserved(self.device_id)
                current_peak = max(allocated, reserved)

            if current_peak > self.threshold_bytes:
                current_gb = current_peak / (1024 ** 3)
                raise RuntimeError(
                    f"\n🚨 [VRAMGuard 硬性熔斷觸發]\n"
                    f"當前佔用: {current_gb:.2f} GB | 警戒水位: {self.threshold_gb:.2f} GB | 物理總量: {self.total_vram_gb:.2f} GB\n"
                    f"已超過安全水位，系統強制截斷去噪步驟以防 Linux OOM Killer 癱瘓伺服器！"
                )

        return True
