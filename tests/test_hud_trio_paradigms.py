# -*- coding: utf-8 -*-
"""
Tests for 7-Inch HUD Sovereign Upgrade:
1. Focus Mode (聚焦模式 · 原位平滑撐開 ✕ 門禁呼吸燈連動 ✕ 8% 反饋閉環)
2. Portfolio Inspector (10項交付物扇形檢視器 · 扇形疊放 ✕ 左預覽右合規 ✕ 縮圖快切)
3. Creative Studio (4K多版對比工作區 · 三欄連動 ✕ 16:9/9:16 即時比例變形 ✕ 算力定案渲染)
"""

from src.touch_hud_7inch import HUD_7INCH_HTML


def test_hud_navbar_present():
    """Verify that all 4 sovereign views are in navbar."""
    assert "hud-mode-navbar" in HUD_7INCH_HTML
    assert "btn-mode-classic" in HUD_7INCH_HTML
    assert "btn-mode-focus" in HUD_7INCH_HTML
    assert "btn-mode-portfolio" in HUD_7INCH_HTML
    assert "btn-mode-studio" in HUD_7INCH_HTML


def test_hud_focus_mode_elements():
    """Verify Focus Mode features: hero card, drawer, stages."""
    assert "view-focus" in HUD_7INCH_HTML
    assert "focus-hero-card" in HUD_7INCH_HTML
    assert "focus-pipeline-drawer" in HUD_7INCH_HTML
    assert "focus-progress-bar" in HUD_7INCH_HTML
    assert "focus-progress-fill" in HUD_7INCH_HTML
    assert "focus-stages-grid" in HUD_7INCH_HTML
    assert "STAGE 01" in HUD_7INCH_HTML
    assert "STAGE 02" in HUD_7INCH_HTML
    assert "STAGE 03" in HUD_7INCH_HTML
    assert "STAGE 04" in HUD_7INCH_HTML
    assert "focus-action-dock" in HUD_7INCH_HTML


def test_hud_portfolio_inspector_elements():
    """Verify Portfolio Inspector features: deck, 10 cards, split."""
    assert "view-portfolio" in HUD_7INCH_HTML
    assert "portfolio-deck-wrapper" in HUD_7INCH_HTML
    assert "portfolio-stage-split" in HUD_7INCH_HTML
    assert "portfolio-compliance-box" in HUD_7INCH_HTML
    assert "portfolio-thumb-strip" in HUD_7INCH_HTML
    for i in range(10):
        assert f"deck-card-{i}" in HUD_7INCH_HTML
        assert f"thumb-{i}" in HUD_7INCH_HTML
    assert "0% CJK Leak" in HUD_7INCH_HTML
    assert "chk-cjk" in HUD_7INCH_HTML
    assert "chk-pages" in HUD_7INCH_HTML
    assert "chk-safe" in HUD_7INCH_HTML
    assert "chk-zdr" in HUD_7INCH_HTML


def test_hud_creative_studio_elements():
    """Verify Creative Studio features: 3-column layout, script, 3 previews."""
    assert "view-studio" in HUD_7INCH_HTML
    assert "studio-container" in HUD_7INCH_HTML
    assert "studio-col-left" in HUD_7INCH_HTML
    assert "studio-col-center" in HUD_7INCH_HTML
    assert "studio-col-right" in HUD_7INCH_HTML
    assert "studio-prompt-input" in HUD_7INCH_HTML
    assert "studio-previews-deck" in HUD_7INCH_HTML
    assert "prev-card-a" in HUD_7INCH_HTML
    assert "prev-card-b" in HUD_7INCH_HTML
    assert "prev-card-c" in HUD_7INCH_HTML
    assert "aspect-16-9" in HUD_7INCH_HTML
    assert "aspect-9-16" in HUD_7INCH_HTML
    assert "ratio-btn-16-9" in HUD_7INCH_HTML
    assert "ratio-btn-9-16" in HUD_7INCH_HTML


def test_hud_er_board_paradigm():
    """Verify GitLab Duo ER Board 4-Agent + User-Driven Closure features."""
    assert "focus-preset-bar" in HUD_7INCH_HTML
    assert "btn-preset-stamping" in HUD_7INCH_HTML
    assert "btn-preset-er" in HUD_7INCH_HTML
    assert "focus-card-er" in HUD_7INCH_HTML
    assert "WO-ER404" in HUD_7INCH_HTML
    assert "er-pipeline-drawer" in HUD_7INCH_HTML
    assert "er-stages-grid" in HUD_7INCH_HTML or "stages-5" in HUD_7INCH_HTML
    # 5 Stages check
    assert "檢傷分類 (Triage)" in HUD_7INCH_HTML
    assert "外科手術 (Surgery)" in HUD_7INCH_HTML
    assert "第二意見 (2nd Opinion)" in HUD_7INCH_HTML
    assert "合併部署 (Deploy)" in HUD_7INCH_HTML
    assert "使用者閉環 (Closure)" in HUD_7INCH_HTML
    # Core mechanisms
    assert "Playwright" in HUD_7INCH_HTML
    assert "Twilio" in HUD_7INCH_HTML
    assert "Margaret" in HUD_7INCH_HTML
    assert "switchFocusPreset" in HUD_7INCH_HTML
    assert "resolveErUserClosure" in HUD_7INCH_HTML
