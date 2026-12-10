# -*- coding: utf-8 -*-
"""Lean adapter 誠實性測試：不得在未執行 Lean 時回報 VERIFIED。"""
import importlib.util
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

_ADAPTER = (Path(__file__).resolve().parents[1] / "04_功能模組庫_Level2_Modules"
            / "02_Tier2_符號形式化驗證腦" / "lean4_prover_verifier" / "adapter.py")
_spec = importlib.util.spec_from_file_location("lean4_adapter_honesty", _ADAPTER)
mod = importlib.util.module_from_spec(_spec)
sys.modules["lean4_adapter_honesty"] = mod  # dataclass 解析註解需要
_spec.loader.exec_module(mod)


@pytest.fixture
def adapter():
    return mod.Lean4ProverAdapter()


def test_without_lean_binary_never_reports_verified(adapter, monkeypatch):
    monkeypatch.setattr(mod.shutil, "which", lambda name: None)
    v = adapter.verify_lean_theorem("state_machine_safe.lean", "T")
    assert v.status == "SCAN_ONLY"
    assert v.verification_method == "text_scan_only"
    assert "NOT machine-checked" in v.details


def test_lean_accepts_gives_verified(adapter, monkeypatch):
    monkeypatch.setattr(mod.shutil, "which", lambda name: "fake-lean")
    monkeypatch.setattr(mod.subprocess, "run", lambda *a, **k: SimpleNamespace(returncode=0, stdout="", stderr=""))
    v = adapter.verify_lean_theorem("state_machine_safe.lean", "T")
    assert v.status == "VERIFIED" and v.verification_method == "lean_kernel"


def test_lean_rejects_gives_rejected(adapter, monkeypatch):
    monkeypatch.setattr(mod.shutil, "which", lambda name: "fake-lean")
    monkeypatch.setattr(mod.subprocess, "run", lambda *a, **k: SimpleNamespace(returncode=1, stdout="", stderr="error: unknown"))
    v = adapter.verify_lean_theorem("state_machine_safe.lean", "T")
    assert v.status == "REJECTED" and v.sha256_customs_signature == ""


def test_lean_warning_sorry_gives_rejected(adapter, monkeypatch):
    monkeypatch.setattr(mod.shutil, "which", lambda name: "fake-lean")
    monkeypatch.setattr(mod.subprocess, "run",
                        lambda *a, **k: SimpleNamespace(returncode=0, stdout="declaration uses 'sorry'", stderr=""))
    assert adapter.verify_lean_theorem("state_machine_safe.lean", "T").status == "REJECTED"


def test_lean_crash_gives_rejected(adapter, monkeypatch):
    def boom(*a, **k):
        raise subprocess.TimeoutExpired("lean", 120)
    monkeypatch.setattr(mod.shutil, "which", lambda name: "fake-lean")
    monkeypatch.setattr(mod.subprocess, "run", boom)
    assert adapter.verify_lean_theorem("state_machine_safe.lean", "T").status == "REJECTED"


def test_signature_binds_method(adapter, monkeypatch):
    monkeypatch.setattr(mod.shutil, "which", lambda name: None)
    scan = adapter.verify_lean_theorem("state_machine_safe.lean", "T").sha256_customs_signature
    monkeypatch.setattr(mod.shutil, "which", lambda name: "fake-lean")
    monkeypatch.setattr(mod.subprocess, "run", lambda *a, **k: SimpleNamespace(returncode=0, stdout="", stderr=""))
    real = adapter.verify_lean_theorem("state_machine_safe.lean", "T").sha256_customs_signature
    assert scan != real  # 文字掃描的簽章不能冒充 Lean 核驗


def test_purge_zdr_measures_real_residue(adapter):
    adapter._proof_cache = bytearray(b"\xAA" * 64)
    assert adapter.purge_zdr() == 0.0
    assert adapter._proof_cache == bytearray()
