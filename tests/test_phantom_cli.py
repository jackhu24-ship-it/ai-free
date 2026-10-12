# -*- coding: utf-8 -*-
"""
tests/test_phantom_cli.py
=============================================================================
單元測試: PHANToM Grid 主神兵 CLI 數字捷徑與選單功能
=============================================================================
"""

import subprocess
import sys
import pytest


def test_phantom_cli_help():
    cmd = [sys.executable, "phantom_cli.py", "--help"]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    assert res.returncode == 0
    assert "PHANToM Grid" in res.stdout
    assert "status" in res.stdout


def test_phantom_cli_numeric_shortcut_1():
    # 測試數字 1 直達 status
    cmd = [sys.executable, "phantom_cli.py", "1"]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    assert res.returncode == 0
    assert "13 把神兵戰備現況" in res.stdout


def test_phantom_cli_numeric_shortcut_4():
    # 測試數字 4 直達 guard
    cmd = [sys.executable, "phantom_cli.py", "4"]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    assert res.returncode == 0
    assert "50GB" in res.stdout


def test_phantom_cli_numeric_shortcut_5():
    # 測試數字 5 直達 audit
    cmd = [sys.executable, "phantom_cli.py", "5"]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    assert res.returncode == 0
    assert "ZDR" in res.stdout
