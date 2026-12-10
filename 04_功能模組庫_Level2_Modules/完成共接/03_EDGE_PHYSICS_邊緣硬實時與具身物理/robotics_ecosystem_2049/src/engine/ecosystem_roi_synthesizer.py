"""
PHANToM Grid - PG-MOD-62-ROBOTICS-ECOSYSTEM-2049: Track B1 Core Engine
Synthesizes Unit Economics, Payback Velocity, and Recurring Cash Flow
across the 4 Robotics Aftermarket Pillars: Sell, Deploy, Repair, Train.
Commander Xiaomi Rule 202 Upgrades:
1. Prevents negative monthly recurring cashflow from being masked by `max(1.0, ...)`.
2. Applies Pre-ZDR Reusable Skill Cartridge COGS reduction ($1150 -> $650/unit) on repeat factories.
Pure ASCII Compliant per Section 3.4.24.
"""
from typing import Any, Dict


class EcosystemROISynthesizer:
    def __init__(self, target_unit_cost_usd: float = 1400.0, max_payback_months: float = 18.0) -> None:
        self.target_unit_cost_usd = target_unit_cost_usd
        self.max_payback_months = max_payback_months

    def evaluate_service_economics(
        self,
        fleet_size: int,
        unit_hardware_cost_usd: float,
        monthly_raas_fee_usd: float = 280.0,
        deployment_fee_per_unit_usd: float = 450.0,
        annual_maintenance_fee_usd: float = 360.0,
        skill_training_fee_usd: float = 520.0,
        reused_skill_cartridge: bool = False,
    ) -> Dict[str, Any]:
        if fleet_size <= 0 or unit_hardware_cost_usd <= 0:
            raise ValueError("INVALID_FLEET_OR_UNIT_COST")

        total_capex_usd = fleet_size * unit_hardware_cost_usd
        upfront_service_rev_usd = fleet_size * (deployment_fee_per_unit_usd + skill_training_fee_usd)
        monthly_recurring_rev_usd = fleet_size * (
            monthly_raas_fee_usd + (annual_maintenance_fee_usd / 12.0)
        )
        annual_gross_rev_usd = upfront_service_rev_usd + (monthly_recurring_rev_usd * 12.0)

        # Rule 202 Upgrade: Reusing Pre-ZDR Skill Cartridge lowers annual service COGS from $1150 to $650/unit
        unit_cogs_usd = 650.0 if reused_skill_cartridge else 1150.0
        annual_service_cogs_usd = fleet_size * unit_cogs_usd
        annual_gross_profit_usd = annual_gross_rev_usd - annual_service_cogs_usd
        gross_margin_pct = round((annual_gross_profit_usd / annual_gross_rev_usd) * 100.0, 2)

        net_capex_after_upfront = max(0.0, total_capex_usd - upfront_service_rev_usd)
        raw_monthly_net_cashflow = monthly_recurring_rev_usd - (annual_service_cogs_usd / 12.0)

        # Rule 202 Fix: Never mask negative monthly cashflow with max(1.0, ...)
        if raw_monthly_net_cashflow <= 0.0:
            payback_months = 999.0
            payback_compliant = False
        else:
            payback_months = round(net_capex_after_upfront / raw_monthly_net_cashflow, 2)
            payback_compliant = payback_months <= self.max_payback_months

        return {
            "fleet_size": fleet_size,
            "total_capex_usd": round(total_capex_usd, 2),
            "annual_gross_rev_usd": round(annual_gross_rev_usd, 2),
            "gross_margin_pct": gross_margin_pct,
            "monthly_net_cashflow_usd": round(raw_monthly_net_cashflow, 2),
            "payback_months": payback_months,
            "payback_compliant": payback_compliant,
            "reused_skill_cartridge_boost": reused_skill_cartridge,
        }

    def evaluate_economics(
        self,
        payload: Dict[str, Any],
        reused_skill_cartridge: bool = False,
    ) -> Dict[str, Any]:
        if bool(payload.get("heavy_custom_silicon_rd", False)):
            return {
                "roi_status": "CUSTOM_SILICON_CAPEX_REJECTED_SWITCH_TO_OEM",
                "payback_months": 99.0,
                "gross_margin_pct": 0.0,
                "approved": False,
                "payback_compliant": False,
                "damping_scalar": 1.35,
            }
        if bool(payload.get("bare_metal_unintegrated_sale", False)):
            return {
                "roi_status": "BARE_METAL_IDLE_PROP_REJECTED",
                "payback_months": 48.0,
                "gross_margin_pct": 12.0,
                "approved": False,
                "payback_compliant": False,
                "damping_scalar": 1.35,
            }
        econ = self.evaluate_service_economics(
            fleet_size=int(payload.get("fleet_size", payload.get("robot_fleet_size", 50))),
            unit_hardware_cost_usd=float(payload.get("unit_hardware_cost_usd", 1400.0)),
            monthly_raas_fee_usd=float(payload.get("monthly_raas_fee_usd", 280.0)),
            deployment_fee_per_unit_usd=float(payload.get("deployment_fee_per_unit_usd", 450.0)),
            annual_maintenance_fee_usd=float(payload.get("annual_maintenance_fee_usd", 360.0)),
            skill_training_fee_usd=float(payload.get("skill_training_fee_usd", 520.0)),
            reused_skill_cartridge=reused_skill_cartridge,
        )
        approved = econ["payback_compliant"]
        return {
            **econ,
            "roi_status": "ECOSYSTEM_ROI_APPROVED" if approved else "PAYBACK_EXCEEDS_18M_REJECTED",
            "approved": approved,
            "damping_scalar": 1.0 if approved else 1.35,
        }


EcosystemRoiSynthesizer = EcosystemROISynthesizer
