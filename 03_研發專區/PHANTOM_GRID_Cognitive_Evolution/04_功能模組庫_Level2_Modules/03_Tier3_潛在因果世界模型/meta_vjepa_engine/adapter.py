# -*- coding: utf-8 -*-
"""
PHANToM Grid :: Meta V-JEPA 統一轉接器 (UBI Adapter)
依據 SPEC_42 標準實作世界模型因果接口
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from latent_dynamics_predictor import CausalTrajectory, LatentDynamicsPredictor


class VJEPAEngineAdapter:
    """
    Meta V-JEPA 專屬 UBI 轉接適配器
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        cfg = config or {}
        self.predictor = LatentDynamicsPredictor(
            feature_dim=cfg.get("feature_dim", 1024),
            horizon_steps=cfg.get("prediction_horizon_steps", 15),
            max_vram_gb=cfg.get("max_vram_gb", 50.0),
        )

    def predict_causal_future(
        self,
        raw_state: Dict[str, Any],
        action: Dict[str, Any],
    ) -> CausalTrajectory:
        """抽取特徵並預測未來 15 秒狀態"""
        z_t = self.predictor.extract_latent_embedding(raw_state)
        traj = self.predictor.predict_15s_trajectory(z_t, action)
        return traj

    def purge_zdr(self) -> float:
        """物理清零敏感特徵快取"""
        return self.predictor.purge_zdr()
