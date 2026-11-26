"""單元閉環：專案骨架、四圖一表、mmd 與基礎元件完整性。"""
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
DRAWERS = ["00_Strategy_and_Charter", "01_Specs", "02_SourceCode", "tests",
           "03_CoverImage_16x9", "04_Slides_PDF", "05_DemoVideo_1440P", "06_LiveApp",
           "07_SubmissionPackage", "08_AuditReceipts", "09_ChaosReports", "10_Releases"]
MMDS = ["spec_01_system_topology", "spec_02_lifecycle_sequence", "spec_03_state_machine",
        "spec_04_chaos_defense_tree", "spec_05_gantt_roadmap"]


@pytest.mark.parametrize("d", DRAWERS)
def test_drawer_exists(d):
    assert (ROOT / d).is_dir()


@pytest.mark.parametrize("m", MMDS)
def test_mmd_present_and_nonempty(m):
    f = ROOT / "01_Specs" / "mmd" / f"{m}.mmd"
    assert f.is_file() and f.stat().st_size > 50


def test_spec_five_tables_and_figures():
    names = {p.name for p in (ROOT / "01_Specs").glob("SPEC_0*.md")}
    assert len(names) >= 6


def test_vram_breaker():
    from circuit_breaker import CircuitBreakerTripped, check_vram
    assert check_vram(16.4)
    with pytest.raises(CircuitBreakerTripped):
        check_vram(50.01)
