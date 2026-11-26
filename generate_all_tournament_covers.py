#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
Generates 1920x1080 (16:9) Tournament Cover Banners in:
1. Each tournament's `03_CoverImage_16x9/cover_image_16x9.png` AND tournament root `cover_image_16x9.png`
2. Centralized VIP drawer: `G:\我的雲端硬碟\260803_opencode\00_👑_霸丸總指揮官專用特區\04_賽事戰報與提交文案\賽事封面圖_Covers\`
"""
import shutil
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


def get_font(size: int):
    for fpath in [
        r"C:\Windows\Fonts\msjhbd.ttc",
        r"C:\Windows\Fonts\arialbd.ttf",
        r"C:\Windows\Fonts\consolab.ttf",
    ]:
        if Path(fpath).exists():
            try:
                return ImageFont.truetype(fpath, size)
            except Exception:
                pass
    return ImageFont.load_default()


def render_cover(out_path: Path, badge_text: str, main_title: str, sub_title: str, metrics: list, accent: str) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGB", (1920, 1080), "#070b14")
    draw = ImageDraw.Draw(img)

    # Cyber grid lines
    for x in range(0, 1920, 80):
        draw.line([(x, 0), (x, 1080)], fill="#0f172a", width=1)
    for y in range(0, 1080, 80):
        draw.line([(0, y), (1920, y)], fill="#0f172a", width=1)

    # Outer glowing frame
    draw.rounded_rectangle((45, 45, 1875, 1035), radius=24, outline=accent, width=5)
    draw.rounded_rectangle((60, 60, 1860, 1020), radius=18, outline="#1e293b", width=2)

    # Top Badge
    draw.rounded_rectangle((110, 110, 980, 180), radius=12, fill="#111827", outline=accent, width=3)
    draw.text((135, 125), badge_text, fill=accent, font=get_font(30))

    # Main Title & Subtitle
    draw.text((110, 230), "PHANTOM GRID :: SOVEREIGN AI", fill="#38bdf8", font=get_font(44))
    draw.text((110, 305), main_title, fill="#f8fafc", font=get_font(62))
    draw.text((110, 405), sub_title, fill="#94a3b8", font=get_font(34))

    # 3 Metric Cards
    card_w = 520
    for idx, (m_val, m_lbl) in enumerate(metrics):
        cx = 110 + idx * (card_w + 45)
        cy = 520
        draw.rounded_rectangle((cx, cy, cx + card_w, cy + 250), radius=16, fill="#0f172a", outline=accent, width=3)
        draw.text((cx + 35, cy + 45), m_val, fill="#fbbf24", font=get_font(58))
        draw.text((cx + 35, cy + 145), m_lbl, fill="#e2e8f0", font=get_font(28))

    # Bottom Sovereign Nameplate (<= 68% width, >= 48px safe margin)
    draw.rounded_rectangle((110, 855, 1380, 965), radius=14, fill="#1e293b", outline="#38bdf8", width=3)
    draw.text(
        (140, 890),
        "Lead Architect: JACK HU (Solo HITL Sovereign)  |  12-Track PG-NEXUS-CORE  |  2-Pass ZDR 0.00MB",
        fill="#f8fafc",
        font=get_font(26),
    )
    img.save(out_path)


def main() -> None:
    gd = Path(r"G:\我的雲端硬碟\260803_opencode")
    vip_covers = gd / "00_👑_霸丸總指揮官專用特區" / "04_賽事戰報與提交文案" / "賽事封面圖_Covers"
    vip_covers.mkdir(parents=True, exist_ok=True)

    specs = [
        (
            "202612_Cortensor_Agentic_SDK_Hackathon_5",
            "Cortensor5_Cover_16x9.png",
            "DORAHACKS :: CORTENSOR HACKATHON #5",
            "Quantum-Entangled Agentic Swarm SDK",
            "OpenAI-Compatible Decentralized Multi-Agent SDK & Anti-Loop Vigil Guard",
            [("100.0%", "Quantum Wavefunction Sync"), ("0.88 us", "Zero-Copy SRAM Latency"), ("10,000x", "Adversarial Chaos Immunity")],
            "#38bdf8",
        ),
        (
            "202611_Mozilla_Otari_LLM_Gateway_Hackathon",
            "Mozilla_Otari_Cover_16x9.png",
            "DORAHACKS :: MOZILLA OTARI HACKATHON",
            "Otari Open-Weight LLM Gateway & Router",
            "Zero-Token SRAM Cache + Riemannian Geodesic Routing (<3ms) for Open-Weight Models",
            [("0 Token", "Tier-1 Native SRAM Cache"), ("< 3.0 ms", "Riemannian Geodesic Route"), ("0.00 MB", "2-Pass Physical ZDR Wipe")],
            "#f59e0b",
        ),
        (
            "202610_Google_APAC_Meet_The_Builders",
            "Google_MeetTheBuilders_Cover_16x9.png",
            "GOOGLE CLOUD APAC :: MEET THE BUILDERS 2026",
            "Sovereign Multi-Agent & Edge AI Platform",
            "Powered by Gemini 2.5 Pro, Gemma 4, Vertex AI & Google Antigravity SDK",
            [("71 Units", "Co-Integrated Sovereign Modules"), ("<= 1.85us", "On-Chip SRAM Kernel"), ("0.00 MB", "ASIL-D 50GB Fuse & ZDR")],
            "#10b981",
        ),
        (
            "202611_Future_Health_Innovation_AbuDhabi",
            "AbuDhabi_FutureHealth_Cover_16x9.png",
            "MICROSOFT x MBZUAI :: FUTURE HEALTH ($105K)",
            "Federated Clinical Edge AI & ZDR Guard",
            "Sub-Microsecond Vital Telemetry Triage with HIPAA/ADHICS Zero Patient Data Leakage",
            [("1.18 us", "Clinical Edge Inference"), ("1.35x", "Hallucination Drift Clamp"), ("0.00 MB", "HIPAA/ADHICS 2-Pass ZDR")],
            "#a855f7",
        ),
    ]

    for t_folder, vip_name, badge, m_title, s_title, metrics, accent in specs:
        t_dir = gd / "01_賽事專區" / t_folder
        cov_dir = t_dir / "03_CoverImage_16x9"
        cov_file = cov_dir / "cover_image_16x9.png"
        render_cover(cov_file, badge, m_title, s_title, metrics, accent)
        shutil.copy2(cov_file, t_dir / "cover_image_16x9.png")
        shutil.copy2(cov_file, vip_covers / vip_name)
        print(f"[COVER GENERATED] {cov_file}")

    # Also copy Nebius x NVIDIA cover into VIP covers drawer
    nebius_cov = gd / "01_賽事專區/202610_Nebius_NVIDIA_Global_AI_Hackathon/03_CoverImage_16x9/cover_image_16x9.png"
    if nebius_cov.exists():
        shutil.copy2(nebius_cov, vip_covers / "Nebius_NVIDIA_Cover_16x9.png")
        shutil.copy2(
            nebius_cov,
            gd / "01_賽事專區/202610_Nebius_NVIDIA_Global_AI_Hackathon/cover_image_16x9.png",
        )
    print(f"[ALL COVERS SYNCED TO VIP DRAWER] -> {vip_covers}")


if __name__ == "__main__":
    main()
