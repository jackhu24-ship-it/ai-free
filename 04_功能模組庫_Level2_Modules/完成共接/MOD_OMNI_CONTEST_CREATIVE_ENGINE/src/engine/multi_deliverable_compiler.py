# -*- coding: utf-8 -*-
from typing import Dict, Any

class MultiDeliverableCompiler:
    def compile_all(self, contest_ctx: Dict[str, Any], damping_scalar: float = 1.0) -> Dict[str, Any]:
        palette = contest_ctx["palette"]
        restraint = contest_ctx["restraint_law"]

        ratio_sum = round(
            restraint["matte_black_ratio"]
            + restraint["titanium_white_ratio"]
            + restraint["tech_amber_accent_ratio"],
            2,
        )
        assert ratio_sum == 1.00, "85/10/5 Visual Restraint Law ratios must sum to 1.00"
        assert restraint["title_safe_box_ratio"] == 0.80, "80% Title Safe Box is mandatory for SS-Grade"

        video_storyboard = {
            "grade": "SS-TIER-SOVEREIGN",
            "resolution": "2560x1440",
            "title_safe_box": 0.80,
            "restraint_85_10_5": [0.85, 0.10, 0.05],
            "hero_h1_pt": restraint["hero_h1_pt"],
            "damping_scalar": damping_scalar,
            "template": contest_ctx["template_id"],
            "skin_id": contest_ctx["skin_id"],
            "scenes": [
                {"id": "S01", "time": "00:00-00:03", "type": "3S_CONCLUSION_FIRST_HOOK", "text": contest_ctx["three_sec_hook"], "accent": palette["primary_accent"]},
                {"id": "S02", "time": "00:03-00:35", "type": "VISUAL_METAPHOR_MANIFOLD", "visual": contest_ctx["visual_metaphor"], "accent": palette["secondary_accent"]},
                {"id": "S03", "time": "00:35-01:15", "type": "LIVE_TELEMETRY_PROOF", "metrics": contest_ctx["target_metrics"], "accent": palette["telemetry_ok"]},
                {"id": "S04", "time": "01:15-01:30", "type": "SOVEREIGN_CLOSURE_CAP", "closure": "Top-Cap Border + 3-Pass ZDR 0.00 MB", "accent": palette["alert_amber"]},
            ],
        }

        pitch_deck = {
            "grade": "SS-GRADE-SOVEREIGN-DECK",
            "format": "PDF",
            "page_count": 10,
            "max_pages_allowed": 10,
            "hero_h1_pt": 56,
            "body_font_pt": 22,
            "title_safe_box_ratio": 0.80,
            "ascii_only": True,
            "theme_bg": palette["canvas_bg"],
            "theme_accent": palette["primary_accent"],
            "slides": [
                f"Slide 1 [3s Hook]: {contest_ctx['three_sec_hook']}",
                "Slide 2 [Industry Pain]: Eliminating Post-Deployment Drift & Catastrophic Failure",
                "Slide 3 [Technical Moat]: <= 1.85us Spinal Reflex x In-SRAM Physics-LoRA",
                "Slide 4 [Architecture]: 4-Stage Sovereign Orchestration Blueprint",
                "Slide 5 [Sequence]: Real-Time Closed-Loop Self-Healing Execution",
                "Slide 6 [State Machine]: Deterministic Guardrails & Online Adaptation",
                "Slide 7 [Safety Boundary]: ISO 26262 ASIL-D & 50.0GB VRAM Hard Cutoff",
                "Slide 8 [Business ROI]: 65% Ops Cost Reduction x 0.00% Hardware Damage",
                "Slide 9 [Defense Matrix]: Competitive Moat & Redline Compliance",
                "Slide 10 [Sovereign Closure]: 3-Pass ZDR (0xAA -> 0x55 -> 0x00) Audit Sign-Off",
            ],
        }

        business_plan = {
            "grade": "SS-GRADE-SOVEREIGN-PROPOSAL",
            "format": "PDF",
            "page_count": 12,
            "max_pages_allowed": 12,
            "hero_h1_pt": 48,
            "body_font_pt": 20,
            "title_safe_box_ratio": 0.80,
            "theme_bg": palette["canvas_bg"],
            "theme_accent": palette["secondary_accent"],
            "sections": [
                "P01-P02: Sovereign Executive Summary & 3-Second ROI Thesis",
                "P03-P04: Global B2B / Aerospace / Industrial TAM-SAM-SOM",
                "P05-P07: Embodied Neural Physics & Dual-Track Technical Moat",
                "P08-P09: Enterprise Deployment & Sovereign Licensing Model",
                "P10-P11: 65% OpEx Reduction & 3-Year Unit Economics",
                "P12: ASIL-D, 50GB VRAM Circuit Breaker & ZDR Governance",
            ],
        }

        assert pitch_deck["page_count"] <= pitch_deck["max_pages_allowed"]
        assert business_plan["page_count"] <= business_plan["max_pages_allowed"]
        assert pitch_deck["hero_h1_pt"] >= 40 and pitch_deck["body_font_pt"] >= 18
        assert business_plan["hero_h1_pt"] >= 40 and business_plan["body_font_pt"] >= 18

        return {
            "video_storyboard": video_storyboard,
            "pitch_deck_pdf_spec": pitch_deck,
            "business_plan_pdf_spec": business_plan,
        }
