from typing import Dict, Any, Callable
import torch
from module_kernel import MusicVideoAutoPipelineKernel
from zdr_audit import ZDRAuditLogger


class PHANToMDualStreamAdapter:
    """PHANToM Grid 主管線雙流適配器（本機 Rust/Ollama 與雲端大腦握手介面）"""

    def __init__(self):
        self.kernel = MusicVideoAutoPipelineKernel(target_bpm=128.0, damping_factor=1.35)
        self.audit_logger = ZDRAuditLogger()
        self.registered = False

    def register_to_orchestrator(self, registry: Dict[str, Callable]) -> str:
        module_key = "mod_ai_music_video_pipeline"
        registry[module_key] = self.step_hook
        self.registered = True
        return module_key

    def step_hook(self, packet: Dict[str, Any]) -> Dict[str, Any]:
        audio_tensor: torch.Tensor = packet["audio_features"]
        subtitle_tensor: torch.Tensor = packet["subtitle_timings"]

        outcome = self.kernel.execute(audio_tensor, subtitle_tensor)
        audit_record = self.audit_logger.record_and_seal(
            module_id="mod_ai_music_video_pipeline",
            sha256_fingerprint=outcome["sha256_fingerprint"],
            metadata={
                "damping_events": outcome["damping_events"],
                "patch_mode": outcome["patch_mode"],
            },
        )
        return {
            "module_id": "mod_ai_music_video_pipeline",
            "governance": outcome,
            "audit": audit_record,
        }
