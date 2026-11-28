import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
CH = ROOT / "02_SourceCode" / "track_b_core" / "gear4_lifelong_sleep_chamber"
sys.path.insert(0, str(CH))
from skill_registry import SkillRegistry, SkillRejected, static_check  # noqa: E402

GOOD = "def skill(x):\n    return x + 1\n"
CASES = [{"args": [1], "expected": 2}]


def test_admit_good(tmp_path):
    reg = SkillRegistry(tmp_path / "s.json")
    reg.admit("inc", "加一", GOOD, CASES, tags=["math"])
    assert reg.search("math")[0]["name"] == "inc"
    assert SkillRegistry(tmp_path / "s.json").skills["inc"]["code"] == GOOD  # 持久化


@pytest.mark.parametrize("code", [
    "import os\ndef skill(x): return os.getcwd()",
    "import subprocess\ndef skill(x): return 1",
    "def skill(x): return eval('1')",
    "def skill(x): return open('f').read()",
    "def skill(x): return x.__class__",
    "def other(x): return 1",
    "def skill(x) return",
])
def test_static_rejects(code):
    with pytest.raises(SkillRejected):
        static_check(code)


def test_wrong_expectation_rejected(tmp_path):
    reg = SkillRegistry(tmp_path / "s.json")
    with pytest.raises(SkillRejected):
        reg.admit("inc", "x", GOOD, [{"args": [1], "expected": 99}])
    assert "inc" not in reg.skills


def test_no_cases_rejected(tmp_path):
    with pytest.raises(SkillRejected):
        SkillRegistry(tmp_path / "s.json").admit("inc", "x", GOOD, [])


def test_bad_name_rejected(tmp_path):
    with pytest.raises(SkillRejected):
        SkillRegistry(tmp_path / "s.json").admit("bad name!", "x", GOOD, CASES)


def test_infinite_loop_rejected(tmp_path):
    with pytest.raises(SkillRejected):
        SkillRegistry(tmp_path / "s.json").admit("loop", "x", "def skill(x):\n    while True: pass\n", CASES)


def test_seed_library_all_revalidate():
    lib = CH / "voyager_skill_library" / "skills.json"
    assert lib.is_file(), "先執行 seed_skills.py"
    reg = SkillRegistry(lib)
    assert len(reg.skills) >= 5
    assert set(reg.revalidate_all().values()) == {"PASS"}


def test_tampered_skill_detected(tmp_path):
    p = tmp_path / "s.json"
    reg = SkillRegistry(p)
    reg.admit("inc", "x", GOOD, CASES)
    d = json.loads(p.read_text(encoding="utf-8"))
    d["inc"]["code"] = "import os\ndef skill(x): return 2"
    p.write_text(json.dumps(d), encoding="utf-8")
    assert SkillRegistry(p).revalidate_all()["inc"].startswith("forbidden_import")
