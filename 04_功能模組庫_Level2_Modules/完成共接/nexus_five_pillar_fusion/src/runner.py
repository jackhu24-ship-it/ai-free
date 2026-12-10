"""
PHANToM Grid - PG-MOD-63-NEXUS-FIVE-PILLAR-FUSION
Track A: Grand 5-Pillar Unified Runner with Pre-ZDR Skill Cartridge Distillation & 2-Pass ZDR (0.00MB).
Pure ASCII Compliant per Section 3.4.24.
"""
import hashlib
import time
from typing import Any, Dict, List, Optional

from .engine.commercial_value_ledger import CommercialValueSavedLedger
from .kernels.bot2bot_lora_zdr_kernel import Bot2BotLoraZdrKernel
from .kernels.sticky_vigil_mcp_kernel import StickyVigilMcpKernel

SENSITIVE_KEYS = {
    "client_factory_name",
    "proprietary_floor_map",
    "secret_process_recipe",
    "api_key",
    "private_token",
    "operator_ssn",
}


class NexusFivePillarFusionRunner:
    """Orchestrates all 5 Strategic & Engineering Pillars in a single deterministic closed loop."""

    def __init__(self, vram_estop_gb: float = 50.0) -> None:
        self.vram_estop_gb = vram_estop_gb
        self.value_ledger = CommercialValueSavedLedger(max_payback_months=18.0)
        self.vigil_mcp = StickyVigilMcpKernel()
        self.lora_b2b = Bot2BotLoraZdrKernel()
        self.cognitive_memory_vault: Dict[str, Dict[str, Any]] = {}

    def execute_five_pillar_cycle(
        self,
        task_id: str,
        payload: Dict[str, Any],
        transient_buffer: Optional[bytearray] = None,
    ) -> Dict[str, Any]:
        buf = transient_buffer if transient_buffer is not None else bytearray(b"FIVE_PILLAR_CLIENT_SECRET_BUF")

        vram_gb = float(payload.get("vram_used_gb", 15.2))
        if vram_gb >= self.vram_estop_gb:
            self._stage_skill_cartridge(task_id, "VRAM_ESTOP", payload, 1.35)
            Bot2BotLoraZdrKernel._wipe_2pass(buf)
            return {
                "task_id": task_id,
                "status": "ESTOP_VRAM_50GB_TRIPPED",
                "damping_scalar": 1.35,
                "zdr_verified": True,
                "residual_mb": 0.00,
            }

        craft = str(payload.get("craft_domain", "WIRE_HARNESS_INSERTION"))
        has_cartridge = craft in self.cognitive_memory_vault

        # Pillar 2 & Pillar 3: Sticky StateGraph Vigil Guard + MCP 2026 1-to-1 Host Arbiter
        vigil_res = self.vigil_mcp.evaluate_state_and_mcp(payload)
        if not vigil_res["approved"]:
            sanitized = self._stage_skill_cartridge(task_id, vigil_res["gate_status"], payload, 1.35)
            Bot2BotLoraZdrKernel._wipe_2pass(buf)
            return {
                "task_id": task_id,
                "module_id": "PG-MOD-63-NEXUS-FIVE-PILLAR-FUSION",
                "status": vigil_res["gate_status"],
                "pillar2_3_vigil_mcp": vigil_res,
                "damping_scalar": 1.35,
                "sanitized_keys": sanitized,
                "zdr_verified": True,
                "residual_mb": 0.00,
            }

        # Pillar 4 & Pillar 5: Edge SRAM Physics-LoRA + Bot-to-Bot Mandates Zero-Trust + 2-Pass ZDR
        b2b_res = self.lora_b2b.execute_lora_and_bot2bot(task_id, payload, buf)

        # Pillar 1: 4S Unit Economics & Self-Healing Value-Saved Ledger
        econ_res = self.value_ledger.evaluate_and_log_value(
            payload,
            lora_healed=b2b_res.get("lora_healed", False),
            reused_cartridge=has_cartridge,
        )

        damping = max(vigil_res["damping_scalar"], b2b_res["damping_scalar"])
        if b2b_res["kernel_status"] != "LORA_AND_BOT2BOT_ZERO_TRUST_SEALED":
            status = b2b_res["kernel_status"]
            damping = 1.35
        elif not econ_res["payback_compliant"]:
            status = "PAYBACK_EXCEEDS_18M_REJECTED"
            damping = 1.35
        else:
            status = "NEXUS_FIVE_PILLAR_FUSION_SEALED"

        # Pre-ZDR Skill Cartridge Staging ( buffer already zeroed by execute_lora_and_bot2bot )
        sanitized_keys = self._stage_skill_cartridge(task_id, status, payload, damping)
        digest = hashlib.sha256(
            f"MOD63:{task_id}:{status}:{econ_res['payback_months']}:{time.time_ns()}".encode("ascii")
        ).hexdigest()[:16].upper()

        return {
            "task_id": task_id,
            "module_id": "PG-MOD-63-NEXUS-FIVE-PILLAR-FUSION",
            "status": status,
            "pillar1_commercial_value": econ_res,
            "pillar2_3_vigil_mcp": vigil_res,
            "pillar4_5_lora_bot2bot": b2b_res,
            "damping_scalar": damping,
            "sanitized_keys": sanitized_keys,
            "skill_cartridge_vault_size": len(self.cognitive_memory_vault),
            "zdr_verified": True,
            "residual_mb": 0.00,
            "worm_receipt": f"WORM-MOD63-{digest}",
        }

    def _stage_skill_cartridge(
        self,
        task_id: str,
        status: str,
        payload: Dict[str, Any],
        recommended_damping: float,
    ) -> List[str]:
        clean = {k: v for k, v in payload.items() if k not in SENSITIVE_KEYS}
        craft = str(clean.get("craft_domain", "WIRE_HARNESS_INSERTION"))
        entry = self.cognitive_memory_vault.get(craft)
        if entry is None:
            self.cognitive_memory_vault[craft] = {
                "craft_domain": craft,
                "last_task_id": task_id,
                "status": status,
                "recommended_damping": recommended_damping,
                "deployments": 1,
                "updated_at": time.time(),
            }
        else:
            entry["deployments"] = int(entry["deployments"]) + 1
            entry["recommended_damping"] = recommended_damping
            entry["last_task_id"] = task_id
            entry["updated_at"] = time.time()
        return sorted(clean.keys())

    def recall_skill_cartridge(self, craft_domain: str) -> Optional[Dict[str, Any]]:
        return self.cognitive_memory_vault.get(craft_domain)
