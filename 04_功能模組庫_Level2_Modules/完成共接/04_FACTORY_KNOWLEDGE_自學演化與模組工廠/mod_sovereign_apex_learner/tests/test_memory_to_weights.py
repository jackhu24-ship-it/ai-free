# -*- coding: utf-8 -*-
"""
PHANToM Grid - PG-MOD-103-SOVEREIGN-APEX-LEARNER
Verification for Three-Layer Memory-to-Weights Pipeline.
Pure ASCII compliant (Section 3.4.24).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

MOD_ROOT = Path(__file__).resolve().parents[1]
if str(MOD_ROOT) not in sys.path:
    sys.path.insert(0, str(MOD_ROOT))

from src.engine.memory_to_weights_pipeline import (  # noqa: E402
    CerebellarWeightTrainer,
    DistilledTrainingPool,
    LocalLoRASFTTrainer,
    run_memory_to_weights_cycle,
)


def main() -> None:
    vault_dir = MOD_ROOT / "assets" / "weights_vault"
    report = run_memory_to_weights_cycle(vault_dir=vault_dir)

    assert report["layer1_pool_samples"] >= 6
    assert report["layer2_weights"]["router_acc"] == 1.0
    assert report["layer2_weights"]["critic_acc"] == 1.0
    assert len(report["layer3_adapters"]) == 3
    assert report["layer3_toolchain_ready"] is True
    assert report["layer3_qnx_sft_export"]["samples"] >= 4
    assert report["layer3_atv_asdl_sft_export"]["samples"] >= 2

    smoke = LocalLoRASFTTrainer(vault_dir=vault_dir).verify_peft_lora_smoke("qnx_rust_kernel_debugger")
    assert "adapter_config.json" in smoke["saved_files"]
    assert "adapter_model.safetensors" in smoke["saved_files"]

    # Verify PII redaction in Layer 1
    pool = DistilledTrainingPool(vault_dir=vault_dir)
    redacted = pool.append_pair(
        domain="test_pii",
        prompt_context="User jackhu24@gmail.com passed key sk-secret12345",
        rejected_pitfall="Store raw key gsk_abc123",
        chosen_solution="Redact before distillation",
    )
    assert "jackhu24@gmail.com" not in redacted["prompt"]
    assert "sk-secret12345" not in redacted["prompt"]
    assert "gsk_abc123" not in redacted["rejected"]
    # Remove test_pii row so persistent pool stays clean
    clean_rows = [r for r in pool.load_pairs() if r.get("domain") != "test_pii"]
    pool.pool_path.write_text(
        "".join(json.dumps(r, ensure_ascii=True) + "\n" for r in clean_rows),
        encoding="utf-8",
    )

    # Verify Layer 2 router inference on trained CPU weights
    trainer = CerebellarWeightTrainer(vault_dir=vault_dir)
    assert trainer.predict_route((0.95, 0.20, 0.05, 0.70)) == "RUST_KERNEL"
    assert trainer.predict_route((0.25, 0.20, 0.90, 0.40)) == "OLLAMA_LOCAL"
    assert trainer.predict_route((0.15, 0.75, 0.95, 0.90)) == "GROQ_FREE_CLOUD"

    print(
        f"[PASS] Memory-to-Weights 3-Layer Closure: "
        f"pool={report['layer1_pool_samples']} | "
        f"router_acc={report['layer2_weights']['router_acc']} | "
        f"critic_acc={report['layer2_weights']['critic_acc']} | "
        f"adapters={len(report['layer3_adapters'])} | "
        f"peft_smoke_loss={smoke['smoke_loss']}"
    )


if __name__ == "__main__":
    main()
