# -*- coding: utf-8 -*-
"""
tests/test_brain_bridge.py
=============================================================================
單元測試: 指揮所 ↔ Gemini 核心大腦雙向共接通訊橋 (Official SDK 架構)
=============================================================================
"""

import pytest
from scripts.brain_bridge import get_brain_context, run_bridge_session


def test_get_brain_context():
    context = get_brain_context()
    assert len(context) > 0
    # 確保成功檢測到當前工程的狀態文件內容
    assert "PHANToM Grid" in context
    assert "SpatiotemporalAnchor4D" in context


def test_run_bridge_session_without_key_warning(capsys):
    # 當沒有 GEMINI_API_KEY 且非 dry-run 時輸出告警
    import os
    old_key = os.environ.pop("GEMINI_API_KEY", None)
    try:
        result = run_bridge_session("測試無金鑰提示", dry_run=False, load_env=False)
        captured = capsys.readouterr()
        assert "[Bridge 警告]" in captured.out
        assert result is None
    finally:
        if old_key is not None:
            os.environ["GEMINI_API_KEY"] = old_key


def test_run_bridge_session_dry_run(capsys):
    result = run_bridge_session("請產出相機推軌 task_spec.yaml", dry_run=True)
    captured = capsys.readouterr()
    assert "Dry-Run" in captured.out
    assert result is not None
    assert "det(R)=1.0" in result
    assert "VRAM<=50GB" in result
