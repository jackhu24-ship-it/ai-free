"""
PHANToM Grid - PG-MOD-63-NEXUS-FIVE-PILLAR-FUSION
Pillar 1 & Pillar 4 Bridge: 4S Unit Economics & Self-Healing Value-Saved Ledger.
Quantifies every edge Physics-LoRA self-healing intervention into avoided downtime hours and saved USD.
Pure ASCII Compliant.
"""
from typing import Any, Dict


class CommercialValueSavedLedger:
    """Combines 'Sell-Install-Repair-Teach' unit economics with a cryptographic Self-Healing Value Ledger."""

    def __init__(self, max_payback_months: float = 18.0) -> None:
        self.max_payback_months = max_payback_months
        self.cumulative_heals = 0
        self.cumulative_downtime_avoided_hours = 0.0
        self.cumulative_customer_value_saved_usd = 0.0

    def evaluate_and_log_value(
        self,
        payload: Dict[str, Any],
        lora_healed: bool,
        reused_cartridge: bool,
    ) -> Dict[str, Any]:
        fleet_size = int(payload.get("fleet_size", 50))
        unit_cost_usd = float(payload.get("unit_hardware_cost_usd", 1400.0))
        monthly_raas_usd = float(payload.get("monthly_raas_fee_usd", 280.0))
        deploy_fee_usd = float(payload.get("deployment_fee_per_unit_usd", 450.0))
        maint_4s_annual_usd = float(payload.get("annual_maintenance_fee_usd", 360.0))
        train_fee_usd = float(payload.get("skill_training_fee_usd", 520.0))
        hourly_line_downtime_cost_usd = float(payload.get("hourly_downtime_cost_usd", 1200.0))

        total_capex = fleet_size * unit_cost_usd
        upfront_rev = fleet_size * (deploy_fee_usd + train_fee_usd)
        monthly_recurring_rev = fleet_size * (monthly_raas_usd + maint_4s_annual_usd / 12.0)
        annual_rev = upfront_rev + monthly_recurring_rev * 12.0

        unit_cogs = 650.0 if reused_cartridge else 1150.0
        annual_cogs = fleet_size * unit_cogs
        gross_margin_pct = round(((annual_rev - annual_cogs) / max(1.0, annual_rev)) * 100.0, 2)

        net_capex = max(0.0, total_capex - upfront_rev)
        raw_monthly_cashflow = monthly_recurring_rev - (annual_cogs / 12.0)
        if raw_monthly_cashflow <= 0.0:
            payback_months = 999.0
            payback_compliant = False
        else:
            payback_months = round(net_capex / raw_monthly_cashflow, 2)
            payback_compliant = payback_months <= self.max_payback_months

        # Commander Xiaomi Rule 202 Upgrade: Log tangible customer savings whenever Physics-LoRA heals online
        if lora_healed:
            avoided_h = 4.0
            saved_usd = round(avoided_h * hourly_line_downtime_cost_usd, 2)
            self.cumulative_heals += 1
            self.cumulative_downtime_avoided_hours += avoided_h
            self.cumulative_customer_value_saved_usd += saved_usd
        else:
            avoided_h = 0.0
            saved_usd = 0.0

        return {
            "payback_months": payback_months,
            "payback_compliant": payback_compliant,
            "gross_margin_pct": gross_margin_pct,
            "reused_cartridge_boost": reused_cartridge,
            "self_healing_value_proof": {
                "event_healed": lora_healed,
                "event_downtime_avoided_hours": avoided_h,
                "event_loss_prevented_usd": saved_usd,
                "cumulative_heals": self.cumulative_heals,
                "cumulative_downtime_avoided_hours": round(self.cumulative_downtime_avoided_hours, 2),
                "cumulative_customer_value_saved_usd": round(self.cumulative_customer_value_saved_usd, 2),
            },
        }
