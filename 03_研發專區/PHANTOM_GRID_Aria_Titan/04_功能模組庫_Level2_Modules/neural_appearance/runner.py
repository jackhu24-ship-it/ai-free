import torch
import hashlib
import gc
import weakref
from .triton_kernel import execute_epipolar_render

class PoseAnomalyException(Exception):
    """四元數流形破裂硬熔斷異常"""
    pass

class VRAMOverflowException(Exception):
    """顯存超過 50GB 警戒熔斷異常"""
    pass

class NeuralAppearanceRenderer:
    """
    PHANToM Grid :: Neural Appearance Renderer (PG-MOD-02-NAR)
    四階段狀態機調度執行器
    """
    def __init__(self, vram_limit_gb: float = 50.0):
        self.vram_limit_gb = vram_limit_gb
        self.damping_factor = 1.0
        self.status = "STANDBY"
        self._static_buffer = None

    def _phase1_ingress(self, features: torch.Tensor, poses: torch.Tensor):
        """Phase 1: Ingress Gateway & Contract Guard"""
        if torch.cuda.is_available():
            vram_gb = torch.cuda.max_memory_allocated() / (1024 ** 3)
            if vram_gb > self.vram_limit_gb:
                raise VRAMOverflowException(f"VRAM {vram_gb:.2f}GB 超過熔斷線 {self.vram_limit_gb}GB")
        
        # 檢驗四元數範數 ||q|| = 1.0 (poses 後 4 維為四元數)
        if poses.shape[-1] >= 4:
            q = poses[..., -4:]
            q_norm = torch.norm(q, dim=-1)
            if torch.any(torch.abs(q_norm - 1.0) > 1e-3):
                raise PoseAnomalyException("偵測到四元數流形破裂！||q|| != 1.0，觸發硬熔斷！")

    def _phase2_staging(self, features: torch.Tensor):
        """Phase 2: Static Staging Buffer Pool (零動態分配)"""
        if self._static_buffer is None or self._static_buffer.shape != features.shape:
            self._static_buffer = torch.zeros_like(features)
        self._static_buffer.copy_(features)
        return self._static_buffer

    def _phase3_compute(self, features: torch.Tensor, poses: torch.Tensor, e_photo: float = 0.05):
        """Phase 3: Damping & Convergence FSM"""
        if e_photo > 0.08:
            self.damping_factor = 1.35  # 啟動 1.35x 動態剛性阻尼衰減
            self.status = "DAMPING_LEVEL_1"
        else:
            self.damping_factor = 1.0
            self.status = "NORMAL_RENDERING"

        out = execute_epipolar_render(features, poses, damping=(1.0 / self.damping_factor))
        return out

    def _phase4_governance(self, intermediate_tensor: torch.Tensor, final_output: torch.Tensor) -> str:
        """Phase 4: Governance & ZDR 物理銷毀與 SHA-256 存證"""
        # 1. ZDR 物理置零
        intermediate_tensor.zero_()
        del intermediate_tensor
        gc.collect()

        # 2. SHA-256 狀態指紋簽發
        out_bytes = final_output.detach().cpu().numpy().tobytes()[:64]
        state_hash = hashlib.sha256(out_bytes).hexdigest()
        return state_hash

    def forward(self, features: torch.Tensor, poses: torch.Tensor, e_photo: float = 0.05):
        self._phase1_ingress(features, poses)
        staging_feat = self._phase2_staging(features)
        rendered = self._phase3_compute(staging_feat, poses, e_photo)
        audit_hash = self._phase4_governance(staging_feat, rendered)
        return rendered, audit_hash