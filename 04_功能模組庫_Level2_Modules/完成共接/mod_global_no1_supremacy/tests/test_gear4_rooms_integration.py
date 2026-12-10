"""整合門禁：以子行程執行 Cognitive_Evolution 既有測試（Room 1~5 / Z3 / Lean4）。"""
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
CE_TESTS = ROOT.parents[0] / "PHANTOM_GRID_Cognitive_Evolution" / "07_混沌門禁驗收_Level5_Tests"


def _run() -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-m", "pytest", ".", "-q", "-p", "no:cacheprovider"],
                          cwd=CE_TESTS, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=300)


@pytest.mark.skipif(not CE_TESTS.is_dir(), reason="Cognitive_Evolution 測試抽屜不存在（例如僅複製了本專案）")
def test_cognitive_evolution_suite_passes():
    r = _run()
    if r.returncode != 0:  # 只重試一次，吸收計時抖動；仍失敗則如實回報
        r = _run()
    assert r.returncode == 0, r.stdout[-2000:]
