# -*- coding: utf-8 -*-
import json
from pathlib import Path
from typing import Any, Dict, List
import numpy as np


class SynapticLoRAClosureLoop:
    """
    Stage 3: 固化核心神經升級閉環 (軌跡 JSONL 沉澱 + Zero-Init LoRA 權重微調 + Prompt 瘦身)
    """

    VERBOSE_PROMPT = (
        "Enforce SO(3) det=1.0, geodesic curvature kappa<=0.08, 1.35x damping when 0.08<e<=0.25, "
        "hardware interrupt escape cone when e>0.25 or VRAM>50GB, and 2-Pass ZDR 0xAA->0x00."
    )
    SLIM_PROMPT = "[PG-4D-LORA]"

    def __init__(self, rank: int = 4, alpha: float = 8.0, out_dir: str = "assets/audit_receipts"):
        self.rank = rank
        self.scaling = alpha / float(rank)
        self.out_dir = Path(out_dir)
        self.out_dir.mkdir(parents=True, exist_ok=True)

        rng = np.random.default_rng(42)
        self.W0 = rng.normal(0.0, 0.05, size=(3, 2)).astype(np.float64)
        self.b0 = np.zeros((1, 2), dtype=np.float64)
        self.lora_A = rng.normal(0.0, 0.25, size=(3, rank)).astype(np.float64)
        self.lora_B = np.zeros((rank, 2), dtype=np.float64)

    def forward(self, x: np.ndarray) -> np.ndarray:
        return x @ (self.W0 + self.scaling * (self.lora_A @ self.lora_B)) + self.b0

    def solidify(self, trajectories: List[Dict[str, Any]], epochs: int = 40) -> Dict[str, Any]:
        jsonl_file = self.out_dir / "synaptic_lora_dataset.jsonl"
        xs, ys = [], []
        with open(jsonl_file, "w", encoding="utf-8") as f:
            for t in trajectories:
                rec = {
                    "prompt": self.SLIM_PROMPT,
                    "residual_e": float(t["residual_e"]),
                    "damping_scalar": float(t["damping_scalar"]),
                    "irq_triggered": bool(t["irq_triggered"]),
                }
                f.write(json.dumps(rec) + "\n")
                xs.append([float(t["residual_e"]), float(t.get("vram_gb", 15.0)) / 50.0, 1.0])
                ys.append([float(t["damping_scalar"]), 1.0 if t["irq_triggered"] else 0.0])

        x_mat = np.array(xs, dtype=np.float64)
        y_mat = np.array(ys, dtype=np.float64)
        n = float(len(xs))

        init_loss = 0.0
        final_loss = 0.0
        lr = 0.12
        for ep in range(epochs):
            pred = self.forward(x_mat)
            err = pred - y_mat
            loss = float(np.mean(err ** 2))
            if ep == 0:
                init_loss = loss
            final_loss = loss
            grad = (2.0 / n) * err
            grad_B = self.scaling * (self.lora_A.T @ (x_mat.T @ grad))
            grad_A = self.scaling * ((x_mat.T @ grad) @ self.lora_B.T)
            self.lora_B -= lr * grad_B
            self.lora_A -= lr * grad_A
            self.b0 -= lr * np.sum(grad, axis=0, keepdims=True)

        reduction = 1.0 - (len(self.SLIM_PROMPT) / float(len(self.VERBOSE_PROMPT)))
        return {
            "dataset_path": str(jsonl_file),
            "samples": len(trajectories),
            "initial_loss": init_loss,
            "final_loss": final_loss,
            "prompt_reduction_ratio": reduction,
        }
