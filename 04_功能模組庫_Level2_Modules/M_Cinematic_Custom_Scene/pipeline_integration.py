import base64
import json
import math
import urllib.error
import urllib.request
from pathlib import Path
from typing import Dict, Any, Optional, Union
import numpy as np

from module_kernel import Universal4DKernel, KernelConfig, MODULE_ID
from zdr_audit import ZDRAuditLogger

class OllamaVisionCritic:
    def __init__(
        self,
        endpoint: str = "http://localhost:11434/api/generate",
        model: str = "llama3.2-vision",
        timeout_sec: float = 4.0,
        damping_bounds: tuple = (1.10, 1.80),
        sss_bounds: tuple = (0.45, 0.90),
    ):
        self.endpoint = endpoint
        self.model = model
        self.timeout_sec = float(timeout_sec)
        self.damping_bounds = damping_bounds
        self.sss_bounds = sss_bounds

    def _clamp(self, val: float, bounds: tuple) -> float:
        return max(bounds[0], min(bounds[1], float(val)))

    def inspect_frame(self, frame_bytes: Optional[bytes], step_ratio: float, cur_d: float, cur_s: float) -> Dict[str, Any]:
        if not frame_bytes:
            return {"status": "skipped_no_frame", "damping_factor": cur_d, "particle_sss": cur_s}
        payload = json.dumps({
            "model": self.model,
            "prompt": f"4D QA Critic step={step_ratio:.2f}. Return JSON: {{\"recommended_damping\": float, \"recommended_sss\": float}}",
            "images": [base64.b64encode(frame_bytes).decode("ascii")],
            "format": "json",
            "stream": False,
        }).encode("utf-8")
        req = urllib.request.Request(self.endpoint, data=payload, headers={"Content-Type": "application/json"}, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=self.timeout_sec) as resp:
                v = json.loads(json.loads(resp.read().decode("utf-8")).get("response", "{}"))
            return {
                "status": "ollama_verified",
                "damping_factor": round(self._clamp(v.get("recommended_damping", cur_d), self.damping_bounds), 4),
                "particle_sss": round(self._clamp(v.get("recommended_sss", cur_s), self.sss_bounds), 4),
            }
        except (urllib.error.URLError, TimeoutError, ValueError, KeyError) as exc:
            return {"status": "fallback_deterministic", "error": str(exc), "damping_factor": cur_d, "particle_sss": cur_s}

class DualStreamAdapter:
    def __init__(self, kernel: Universal4DKernel, auditor: ZDRAuditLogger, critic: Optional[OllamaVisionCritic] = None):
        self.kernel = kernel
        self.auditor = auditor
        self.critic = critic or OllamaVisionCritic()

    def step_hook(self, pose: np.ndarray, particles: np.ndarray, step_ratio: float, backlight: float = 0.85, frame_bytes: Optional[bytes] = None) -> Dict[str, Any]:
        fb = None
        if math.isclose(step_ratio, 0.33, abs_tol=0.02) or math.isclose(step_ratio, 0.66, abs_tol=0.02):
            fb = self.critic.inspect_frame(frame_bytes, step_ratio, self.kernel.config.damping_factor, self.kernel.config.particle_sss)
            self.kernel.config.damping_factor = fb["damping_factor"]
            self.kernel.config.particle_sss = fb["particle_sss"]
        res = self.kernel.execute(pose, particles, step_ratio=step_ratio, backlight=backlight)
        res["critic_feedback"] = fb
        res["audit_record"] = self.auditor.record_event(MODULE_ID, step_ratio, res["zdr_governance"])
        return res

def register_to_orchestrator(
    registry: Dict[str, Any],
    spec_path: Optional[Union[str, Path]] = None,
    audit_log_path: str = "zdr_audit_trail.jsonl",
    critic: Optional[OllamaVisionCritic] = None,
) -> DualStreamAdapter:
    sp = Path(spec_path) if spec_path else (Path(__file__).parent / "task_spec.yaml")
    cfg = KernelConfig.from_yaml(sp) if sp.exists() else KernelConfig()
    adapter = DualStreamAdapter(Universal4DKernel(cfg), ZDRAuditLogger(audit_log_path), critic)
    registry[MODULE_ID] = {"module_id": MODULE_ID, "vram_limit_gb": cfg.vram_limit_gb, "step_hook": adapter.step_hook}
    return adapter
