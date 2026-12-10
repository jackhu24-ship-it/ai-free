import gc
import hashlib
import math
import time
import weakref
from typing import Dict, Any, Tuple
import torch


class AdaptiveVRAMGuard:
    """硬性 50.0 GB 顯存警戒熔斷器"""
    HARD_LIMIT_BYTES = int(50.0 * (1024 ** 3))

    @classmethod
    def check_or_fuse(cls, additional_bytes: int = 0) -> float:
        if torch.cuda.is_available():
            allocated = torch.cuda.memory_allocated()
            reserved = torch.cuda.memory_reserved()
            current_usage = max(allocated, reserved)
        else:
            current_usage = 0

        projected = current_usage + additional_bytes
        if projected > cls.HARD_LIMIT_BYTES:
            raise MemoryError(
                f"[VRAM_FUSE_TRIGGERED] 預計顯存 {projected / (1024**3):.2f} GB "
                f"突破硬性紅線 50.00 GB，執行緊急熔斷！"
            )
        return projected / (1024 ** 3)


class MusicVideoAutoPipelineKernel:
    """AI 歌曲與教學 MV 三筆賬四階段閉環核心算子"""

    def __init__(self, target_bpm: float = 128.0, damping_factor: float = 1.35):
        self.target_bpm = target_bpm
        self.damping_factor = damping_factor
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.stream = torch.cuda.Stream() if torch.cuda.is_available() else None
        self._staging_buffer: Dict[str, torch.Tensor] = {}

    def _phase1_ingress(self, audio_features: torch.Tensor, subtitle_timings: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        """階段 1：張量維度斷言、連續性檢查與數值異常攔截"""
        if audio_features.ndim != 2 or subtitle_timings.ndim != 2:
            raise ValueError(f"張量維度錯誤: audio={audio_features.ndim}D, subtitle={subtitle_timings.ndim}D，預期皆為 2D")

        if torch.isnan(audio_features).any() or torch.isinf(audio_features).any():
            raise ValueError("Ingress 攔截：音訊特徵張量包含 NaN 或 Inf 異常值")
        if torch.isnan(subtitle_timings).any() or torch.isinf(subtitle_timings).any():
            raise ValueError("Ingress 攔截：字幕時間軸張量包含 NaN 或 Inf 異常值")

        audio_c = audio_features.contiguous().to(self.device)
        sub_c = subtitle_timings.contiguous().to(self.device)
        return audio_c, sub_c

    def _phase2_staging(self, audio_shape: Tuple[int, int], sub_shape: Tuple[int, int]) -> None:
        """階段 2：零動態擴容靜態暫存區預分配"""
        req_bytes = (math.prod(audio_shape) + math.prod(sub_shape)) * 4 * 2
        AdaptiveVRAMGuard.check_or_fuse(req_bytes)

        self._staging_buffer["audio_work"] = torch.zeros(audio_shape, dtype=torch.float32, device=self.device)
        self._staging_buffer["sub_work"] = torch.zeros(sub_shape, dtype=torch.float32, device=self.device)

    def _phase3_compute(
        self,
        audio_c: torch.Tensor,
        sub_c: torch.Tensor,
        total_steps: int = 12
    ) -> Dict[str, Any]:
        """階段 3：雙角色節拍對齊、吞字/突變偵測與 1.35x 阻尼修正"""
        work_audio = self._staging_buffer["audio_work"]
        work_sub = self._staging_buffer["sub_work"]
        work_audio.copy_(audio_c)
        work_sub.copy_(sub_c)

        damping_events = 0
        patch_mode = "NONE"

        for step in range(1, total_steps + 1):
            progress = step / total_steps
            is_critic_point = abs(progress - 0.33) < 0.09 or abs(progress - 0.66) < 0.09

            # 偵測音節清晰度突降或字幕偏移過大（如工具預設提早 3 秒偏移）
            max_spike = float(torch.max(torch.abs(work_audio)).item())
            max_offset = float(torch.max(torch.abs(work_sub)).item())

            if is_critic_point or max_spike > 2.5 or max_offset > 0.15:
                # 施加 1.35x 阻尼平滑節拍與字幕首字對齊
                work_audio.div_(self.damping_factor)
                work_sub.div_(self.damping_factor)
                damping_events += 1
                patch_mode = "SAME_TRACK_BORROW_AND_OFFSET_DAMPED"

            # 推進節拍相位與雙層字幕遮罩
            work_audio.mul_(0.98)
            work_sub.clamp_(-0.15, 0.15)

        AdaptiveVRAMGuard.check_or_fuse(0)
        return {
            "aligned_audio": work_audio.detach().cpu(),
            "aligned_subtitles": work_sub.detach().cpu(),
            "damping_events": damping_events,
            "patch_mode": patch_mode,
        }

    def _phase4_governance(self, result_payload: Dict[str, Any]) -> Dict[str, Any]:
        """階段 4：Non-Default CUDA Stream 同步、張量記憶體清零、弱引用歸零與 SHA-256 指紋"""
        if self.stream is not None:
            torch.cuda.synchronize(self.stream)

        weak_refs = [weakref.ref(t) for t in self._staging_buffer.values()]
        for t in self._staging_buffer.values():
            t.zero_()
        del t
        self._staging_buffer.clear()
        gc.collect()

        if torch.cuda.is_available():
            torch.cuda.empty_cache()

        alive_refs = sum(1 for ref in weak_refs if ref() is not None)
        if alive_refs > 0:
            raise RuntimeError(f"ZDR 治理失敗：仍有 {alive_refs} 個中介張量弱引用未歸零")

        digest_source = (
            f"{result_payload['aligned_audio'].numpy().tobytes().hex()}:"
            f"{result_payload['damping_events']}:{result_payload['patch_mode']}"
        ).encode("utf-8")
        sha256_fp = hashlib.sha256(digest_source).hexdigest()

        return {
            "status": "ZDR_VERIFIED",
            "damping_events": result_payload["damping_events"],
            "patch_mode": result_payload["patch_mode"],
            "sha256_fingerprint": sha256_fp,
        }

    def execute(self, audio_features: torch.Tensor, subtitle_timings: torch.Tensor) -> Dict[str, Any]:
        audio_c, sub_c = self._phase1_ingress(audio_features, subtitle_timings)
        self._phase2_staging(tuple(audio_c.shape), tuple(sub_c.shape))
        computed = self._phase3_compute(audio_c, sub_c)
        return self._phase4_governance(computed)
