# -*- coding: utf-8 -*-
"""
PHANToM Grid - PG-MOD-103-SOVEREIGN-APEX-LEARNER
Three-Layer Memory-to-Weights Pipeline (Brain Cells):
  Layer 1: Zero-PII SFT / DPO Distillation Pool (context, pitfall, solution)
  Layer 2: Lightweight CPU PyTorch Cerebellar Weights (Router MLP + Critic MLP)
  Layer 3: Domain LoRA Hot-Swap Manifest & Colab/Ollama Adapter Bridge
Pure ASCII compliant (Section 3.4.24).
"""
from __future__ import annotations

import hashlib
import importlib
import importlib.util
import json
import re
from pathlib import Path
from typing import Any, Dict, List, Tuple

import torch
import torch.nn as nn

LORA_TOOLCHAIN_PKGS = ("torch", "transformers", "peft", "trl", "datasets", "accelerate", "gguf")

QNX_WSL2_SEED_PAIRS: List[Tuple[str, str, str, str]] = [
    (
        "qnx_rust_kernel_debugger",
        "QNX 8.0 QEMU multiboot fails with ldd:FATAL libsecpol.so.1",
        "Use virtual=x86_64,bios without ldqnx-64.so.2 or libsecpol.so.1",
        "Use virtual=x86_64,multiboot, startup-x86 -D8250..115200 -zz, ldqnx-64.so.2, libslog2, libsecpol.so.1 and qemu -cpu max",
    ),
    (
        "qnx_rust_kernel_debugger",
        "qnxsoftwarecenter_clt -mirrorBaseline com.qnx.sdp/8.0 hangs or misses target in WSL2",
        "Pass com.qnx.sdp/8.0 or rely on unstable WSL2 DNS",
        "Pin www.qnx.com in /etc/hosts and use -mirrorBaseline qnx800 then -installBaseline com.qnx.qnx800",
    ),
    (
        "qnx_rust_kernel_debugger",
        "How to compile and boot QNX 8.0 Neutrino native driver from WSL2 Ubuntu",
        "Cross-compile on Windows host without qnxsdp-env.sh or run QEMU with network enabled",
        "In WSL2 source /root/qnx800/qnxsdp-env.sh, compile with qcc -Vgcc_ntox86_64 -O2 -Wall -Wextra -Werror, build IFS via mkifs, and boot offline via docker run --rm --network none phantom-qnx-sim qemu-system-x86_64",
    ),
    (
        "qnx_rust_kernel_debugger",
        "Verify /dev/phantom_qnx real-time latency and ZDR invariants in QNX 8.0",
        "Skip hardware latency check or leave residual memory unzeroed",
        "Assert QNX_8_0_NEUTRINO_NATIVE DEV=/dev/phantom_qnx LATENCY_US<=185.0 (observed 154.567 us) DAMPING=1.00 ZDR_RESIDUAL=0",
    ),
]

ATV_ASDL_SEED_PAIRS: List[Tuple[str, str, str, str]] = [
    (
        "atv_asdl_controller",
        "ATV ASDL speed limiter signal path and ECU power suppression mechanism",
        "Cut main battery power or bypass ECU with unverified throttle overrides",
        "Signal path: Speedometer -> ASDL Controller -> ECU -> Ignition/Fuel Injection; Controller drives internal MOSFET to pull down Ignition and Fuel Injection signals to GND, reducing engine power",
    ),
    (
        "atv_asdl_controller",
        "ATV ASDL speedometer menu configuration range and runtime CAN trigger",
        "Hardcode fixed speed limit or skip CAN ID verification from speedometer",
        "Enter Speedometer ASDL menu, set limit between 30 km/hr and 110 km/hr; upon reaching target speed, Speedometer sends CAN ID to ASDL Controller to engage MOS GND pull-down",
    ),
]

ROUTE_LABELS = ("RUST_KERNEL", "OLLAMA_LOCAL", "GROQ_FREE_CLOUD")
DOMAIN_ADAPTERS: Dict[str, Dict[str, str]] = {
    "autocad_harness_inspector": {
        "base_ollama_model": "qwen2.5:3b",
        "adapter_file": "autocad_harness_lora_q4.gguf",
        "purpose": "AutoCAD automotive harness BOM & 5-stage geometry inspection",
    },
    "qnx_rust_kernel_debugger": {
        "base_ollama_model": "phantom-coder:latest",
        "adapter_file": "qnx_rust_kernel_lora_q4.gguf",
        "purpose": "QNX Neutrino 8.0 / Rust <=1.85us microkernel & ZDR debugging",
    },
    "hackathon_deck_provost": {
        "base_ollama_model": "phantom-reviewer:latest",
        "adapter_file": "hackathon_deck_provost_lora_q4.gguf",
        "purpose": "16:9 vector deck, 1440P HUD & 0% CJK / secret leak audit",
    },
}

_PII_PATTERN = re.compile(
    r"([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}|sk-[A-Za-z0-9]+|gsk_[A-Za-z0-9]+|AIza[A-Za-z0-9_-]+|ghp_[A-Za-z0-9]+)"
)


def sanitize_zero_pii(text: str) -> str:
    """Redact emails or API keys and keep Pure ASCII printable characters."""
    redacted = _PII_PATTERN.sub("[REDACTED]", text)
    return "".join(ch for ch in redacted if 32 <= ord(ch) <= 126)


class DistilledTrainingPool:
    """Layer 1: Exports zero-PII (context, rejected_pitfall, chosen_solution) SFT/DPO pairs."""

    def __init__(self, vault_dir: Path) -> None:
        self.vault_dir = Path(vault_dir)
        self.vault_dir.mkdir(parents=True, exist_ok=True)
        self.pool_path = self.vault_dir / "sft_dpo_pool.jsonl"

    def append_pair(
        self,
        domain: str,
        prompt_context: str,
        rejected_pitfall: str,
        chosen_solution: str,
    ) -> Dict[str, Any]:
        entry = {
            "domain": sanitize_zero_pii(domain),
            "prompt": sanitize_zero_pii(prompt_context),
            "rejected": sanitize_zero_pii(rejected_pitfall),
            "chosen": sanitize_zero_pii(chosen_solution),
            "pii_retained": False,
        }
        with open(self.pool_path, "a", encoding="utf-8") as handle:
            handle.write(json.dumps(entry, ensure_ascii=True) + "\n")
        return entry

    def load_pairs(self) -> List[Dict[str, Any]]:
        if not self.pool_path.exists():
            return []
        lines = self.pool_path.read_text(encoding="utf-8").splitlines()
        return [json.loads(line) for line in lines if line.strip()]


class _CerebellarMLP(nn.Module):
    def __init__(self, in_dim: int, hidden_dim: int, out_dim: int) -> None:
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(in_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, out_dim),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.net(x)


class CerebellarWeightTrainer:
    """Layer 2: Trains lightweight Router & Critic PyTorch weights on CPU in milliseconds."""

    def __init__(self, vault_dir: Path) -> None:
        self.vault_dir = Path(vault_dir)
        self.vault_dir.mkdir(parents=True, exist_ok=True)
        self.router_path = self.vault_dir / "router_mlp.pt"
        self.critic_path = self.vault_dir / "critic_mlp.pt"

    def train_router_and_critic(self, epochs: int = 80, seed: int = 2026) -> Dict[str, Any]:
        torch.manual_seed(seed)
        # Features: [latency_sensitivity, vram_pressure, is_natural_language, complexity]
        x_router = torch.tensor(
            [
                [0.95, 0.20, 0.05, 0.70],
                [0.90, 0.30, 0.10, 0.60],
                [0.25, 0.20, 0.90, 0.40],
                [0.30, 0.25, 0.85, 0.50],
                [0.15, 0.75, 0.95, 0.90],
                [0.20, 0.80, 0.90, 0.85],
            ],
            dtype=torch.float32,
        )
        y_router = torch.tensor([0, 0, 1, 1, 2, 2], dtype=torch.long)

        router = _CerebellarMLP(4, 16, 3)
        opt_r = torch.optim.Adam(router.parameters(), lr=0.05)
        loss_fn_r = nn.CrossEntropyLoss()
        for _ in range(epochs):
            opt_r.zero_grad()
            loss_r = loss_fn_r(router(x_router), y_router)
            loss_r.backward()
            opt_r.step()

        # Critic features: [load_ratio, fatigue_damage, confidence] -> [require_1_35x_damping]
        x_critic = torch.tensor(
            [
                [0.35, 0.10, 0.99],
                [0.45, 0.20, 0.98],
                [0.85, 0.70, 0.96],
                [0.92, 0.85, 0.95],
            ],
            dtype=torch.float32,
        )
        y_critic = torch.tensor([[0.0], [0.0], [1.0], [1.0]], dtype=torch.float32)

        critic = _CerebellarMLP(3, 12, 1)
        opt_c = torch.optim.Adam(critic.parameters(), lr=0.05)
        loss_fn_c = nn.BCEWithLogitsLoss()
        for _ in range(epochs):
            opt_c.zero_grad()
            loss_c = loss_fn_c(critic(x_critic), y_critic)
            loss_c.backward()
            opt_c.step()

        torch.save(router.state_dict(), self.router_path)
        torch.save(critic.state_dict(), self.critic_path)

        with torch.no_grad():
            router_acc = float((router(x_router).argmax(dim=1) == y_router).float().mean().item())
            critic_preds = (torch.sigmoid(critic(x_critic)) >= 0.5).float()
            critic_acc = float((critic_preds == y_critic).float().mean().item())

        return {
            "router_path": str(self.router_path),
            "critic_path": str(self.critic_path),
            "router_acc": round(router_acc, 4),
            "critic_acc": round(critic_acc, 4),
            "router_sha256": hashlib.sha256(self.router_path.read_bytes()).hexdigest()[:16],
            "critic_sha256": hashlib.sha256(self.critic_path.read_bytes()).hexdigest()[:16],
        }

    def predict_route(self, features: Tuple[float, float, float, float]) -> str:
        router = _CerebellarMLP(4, 16, 3)
        router.load_state_dict(torch.load(self.router_path, map_location="cpu", weights_only=True))
        router.eval()
        with torch.no_grad():
            idx = int(router(torch.tensor([features], dtype=torch.float32)).argmax(dim=1).item())
        return ROUTE_LABELS[idx]


def probe_local_lora_toolchain() -> Dict[str, Any]:
    """Probe installed local Python LoRA training toolchain."""
    versions: Dict[str, str] = {}
    missing: List[str] = []
    for pkg in LORA_TOOLCHAIN_PKGS:
        if importlib.util.find_spec(pkg) is None:
            versions[pkg] = "MISSING"
            missing.append(pkg)
        else:
            mod = importlib.import_module(pkg)
            versions[pkg] = str(getattr(mod, "__version__", "installed"))
    return {
        "ready": len(missing) == 0,
        "missing": missing,
        "versions": versions,
    }


class LocalLoRASFTTrainer:
    """Layer 3: Exports domain SFT datasets and runs CPU PEFT LoRA smoke verification."""

    def __init__(self, vault_dir: Path) -> None:
        self.vault_dir = Path(vault_dir)
        self.vault_dir.mkdir(parents=True, exist_ok=True)

    def export_sft_dataset(self, domain: str) -> Dict[str, Any]:
        pool = DistilledTrainingPool(vault_dir=self.vault_dir)
        rows = [r for r in pool.load_pairs() if r.get("domain") == domain]
        out_path = self.vault_dir / f"sft_{domain}.jsonl"
        lines: List[str] = []
        for row in rows:
            record = {
                "text": (
                    f"### Domain: {domain}\n"
                    f"### Instruction:\n{row['prompt']}\n"
                    f"### Avoid:\n{row['rejected']}\n"
                    f"### Response:\n{row['chosen']}"
                )
            }
            lines.append(json.dumps(record, ensure_ascii=True))
        out_path.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
        return {"domain": domain, "samples": len(rows), "dataset_path": str(out_path)}

    def verify_peft_lora_smoke(self, domain: str = "qnx_rust_kernel_debugger") -> Dict[str, Any]:
        """Run a zero-download tiny LlamaConfig + PEFT LoRA 1-step train & save smoke test."""
        from peft import LoraConfig, TaskType, get_peft_model
        from transformers import LlamaConfig, LlamaForCausalLM

        torch.manual_seed(2026)
        cfg = LlamaConfig(
            vocab_size=128,
            hidden_size=32,
            intermediate_size=64,
            num_hidden_layers=1,
            num_attention_heads=2,
            num_key_value_heads=2,
        )
        base_model = LlamaForCausalLM(cfg)
        lora_cfg = LoraConfig(
            task_type=TaskType.CAUSAL_LM,
            r=4,
            lora_alpha=8,
            lora_dropout=0.0,
            target_modules=["q_proj", "v_proj"],
        )
        peft_model = get_peft_model(base_model, lora_cfg)
        peft_model.train()
        optimizer = torch.optim.AdamW(peft_model.parameters(), lr=1e-3)
        input_ids = torch.randint(0, 128, (2, 16), dtype=torch.long)
        outputs = peft_model(input_ids=input_ids, labels=input_ids)
        loss_val = float(outputs.loss.item())
        outputs.loss.backward()
        optimizer.step()
        optimizer.zero_grad()

        adapter_dir = self.vault_dir / f"lora_smoke_{domain}"
        adapter_dir.mkdir(parents=True, exist_ok=True)
        peft_model.save_pretrained(str(adapter_dir))
        saved_files = sorted(p.name for p in adapter_dir.iterdir() if p.is_file())
        return {
            "domain": domain,
            "smoke_loss": round(loss_val, 4),
            "adapter_dir": str(adapter_dir),
            "saved_files": saved_files,
        }


class DomainLoRAHotswapBridge:
    """Layer 3: Generates non-destructive Ollama Modelfile & local/Colab QLoRA recipes."""

    def __init__(self, vault_dir: Path) -> None:
        self.vault_dir = Path(vault_dir)
        self.vault_dir.mkdir(parents=True, exist_ok=True)
        self.manifest_path = self.vault_dir / "lora_hotswap_manifest.json"

    def build_manifest(self, pool_count: int) -> Dict[str, Any]:
        toolchain = probe_local_lora_toolchain()
        adapters_out: Dict[str, Any] = {}
        for name, spec in DOMAIN_ADAPTERS.items():
            modelfile_path = self.vault_dir / f"Modelfile.{name}"
            modelfile_content = (
                f"FROM {spec['base_ollama_model']}\n"
                f"# Hot-swap LoRA adapter (enable once trained locally or via Colab T4):\n"
                f"# ADAPTER ./{spec['adapter_file']}\n"
                f"PARAMETER temperature 0.1\n"
                f"SYSTEM \"PHANToM Grid Domain Specialist: {spec['purpose']}\"\n"
            )
            modelfile_path.write_text(modelfile_content, encoding="utf-8")
            adapters_out[name] = {
                **spec,
                "modelfile": str(modelfile_path),
                "base_model_immutable": True,
            }

        manifest = {
            "module_id": "PG-MOD-103-SOVEREIGN-APEX-LEARNER",
            "pool_samples": pool_count,
            "toolchain": toolchain,
            "adapters": adapters_out,
            "training_target": "LOCAL_CPU_PEFT_AND_FREE_CLOUD_T4_QLORA",
        }
        self.manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=True), encoding="utf-8")
        return manifest


def run_memory_to_weights_cycle(vault_dir: Path) -> Dict[str, Any]:
    """Execute full 3-layer Memory-to-Weights cycle (SFT/DPO pool + CPU weights + LoRA bridge)."""
    pool = DistilledTrainingPool(vault_dir=vault_dir)
    existing_prompts = {row.get("prompt") for row in pool.load_pairs()}
    for domain, prompt_ctx, rejected, chosen in QNX_WSL2_SEED_PAIRS + ATV_ASDL_SEED_PAIRS:
        if prompt_ctx not in existing_prompts:
            pool.append_pair(
                domain=domain,
                prompt_context=prompt_ctx,
                rejected_pitfall=rejected,
                chosen_solution=chosen,
            )
    pairs = pool.load_pairs()
    weights_report = CerebellarWeightTrainer(vault_dir=vault_dir).train_router_and_critic()
    manifest = DomainLoRAHotswapBridge(vault_dir=vault_dir).build_manifest(pool_count=len(pairs))
    sft_export = LocalLoRASFTTrainer(vault_dir=vault_dir).export_sft_dataset("qnx_rust_kernel_debugger")
    asdl_sft_export = LocalLoRASFTTrainer(vault_dir=vault_dir).export_sft_dataset("atv_asdl_controller")
    return {
        "layer1_pool_samples": len(pairs),
        "layer2_weights": weights_report,
        "layer3_manifest": str(vault_dir / "lora_hotswap_manifest.json"),
        "layer3_adapters": list(manifest["adapters"].keys()),
        "layer3_toolchain_ready": manifest["toolchain"]["ready"],
        "layer3_qnx_sft_export": sft_export,
        "layer3_atv_asdl_sft_export": asdl_sft_export,
    }
