# -*- coding: utf-8 -*-
import sys, subprocess, json
from pathlib import Path
import pytest

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent.parent))
from tools.phantom_grid_agent.phantom_grid_agent import *


def mk(tmp_path):
    (tmp_path / "a.txt").write_text("hello", encoding="utf-8")
    return builtin_core(str(tmp_path))


def test_happy_path(tmp_path):
    c = mk(tmp_path)
    assert c.execute("add", {"a": 1, "b": 2.5}) == 3.5
    assert c.state == "DONE"


def test_type_mismatch(tmp_path):
    with pytest.raises(ToolRejected) as e:
        mk(tmp_path).execute("add", {"a": "1", "b": 2})
    assert e.value.code == "TYPE_MISMATCH"


def test_missing_required(tmp_path):
    with pytest.raises(ToolRejected) as e:
        mk(tmp_path).execute("add", {"a": 1})
    assert e.value.code == "MISSING_REQUIRED"


def test_unknown_parameter(tmp_path):
    with pytest.raises(ToolRejected) as e:
        mk(tmp_path).execute("add", {"a": 1, "b": 2, "c": 3})
    assert e.value.code == "UNKNOWN_PARAMETER"


def test_unregistered_tool(tmp_path):
    c = mk(tmp_path)
    with pytest.raises(ToolRejected) as e:
        c.execute("rm_rf", {})
    assert e.value.code == "UNREGISTERED_TOOL" and c.state == "REJECTED"


def test_path_read_inside(tmp_path):
    assert mk(tmp_path).execute("read_text", {"path": "a.txt"}) == "hello"


def test_path_traversal_blocked(tmp_path):
    with pytest.raises(ToolRejected) as e:
        mk(tmp_path).execute("read_text", {"path": "../../etc/passwd"})
    assert e.value.code == "PATH_TRAVERSAL"


def test_call_budget(tmp_path):
    c = builtin_core(str(tmp_path)); c.max_calls = 2
    c.execute("echo", {"text": "a"}); c.execute("echo", {"text": "b"})
    with pytest.raises(ToolRejected) as e:
        c.execute("echo", {"text": "c"})
    assert e.value.code == "CALL_BUDGET_EXHAUSTED"


def test_recursion_limit(tmp_path):
    c = ToolCore(str(tmp_path), max_depth=3)
    c.register(Tool("rec", {"type": "object", "properties": {}}, lambda: c.execute("rec", {})))
    with pytest.raises(ToolRejected):
        c.execute("rec", {})
    assert c.depth == 0


def test_tool_exception_contained(tmp_path):
    c = ToolCore(str(tmp_path))
    c.register(Tool("boom", {"type": "object", "properties": {}}, lambda: 1 / 0))
    with pytest.raises(ToolRejected) as e:
        c.execute("boom", {})
    assert e.value.code == "TOOL_ERROR" and c.state == "ERROR"


def test_determinism(tmp_path):
    assert mk(tmp_path).verify_determinism("add", {"a": 1, "b": 2})


def test_nondeterministic_detected(tmp_path):
    import random
    c = ToolCore(str(tmp_path))
    c.register(Tool("rnd", {"type": "object", "properties": {}}, lambda: random.random()))
    assert not c.verify_determinism("rnd", {})


def test_bad_schema_rejected():
    with pytest.raises(ValueError):
        check_schema({"type": "wat"})
    with pytest.raises(ValueError):
        check_schema({"type": "object", "properties": {}, "required": ["x"]})


def test_svg_and_cli(tmp_path):
    c = mk(tmp_path); c.execute("echo", {"text": "hi"})
    assert "pg-agent" in Path(generate_svg(c, str(tmp_path / "t.svg"))).read_text(encoding="utf-8")
    r = subprocess.run([sys.executable, "-X", "utf8", str(D / "phantom_grid_agent.py"), "execute", "add",
                        "--args", '{"a":2,"b":3}'], capture_output=True, text=True, encoding="utf-8", errors="replace")
    assert r.returncode == 0 and "5" in r.stdout
