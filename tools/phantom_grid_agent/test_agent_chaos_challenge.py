# -*- coding: utf-8 -*-
"""Rule 26 Stage 2 chaos quenching: pg-agent"""
import sys, os, random, time
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
from tools.phantom_grid_agent.phantom_grid_agent import *


def core(tmp_path):
    (tmp_path / "ok.txt").write_text("x", encoding="utf-8")
    return builtin_core(str(tmp_path))


def test_chaos_bool_is_not_number(tmp_path):
    with pytest.raises(ToolRejected) as e:
        core(tmp_path).execute("add", {"a": True, "b": 1})
    assert e.value.code == "TYPE_MISMATCH"


@pytest.mark.parametrize("bad", [float("nan"), float("inf"), float("-inf")])
def test_chaos_nan_inf_rejected(tmp_path, bad):
    with pytest.raises(ToolRejected):
        core(tmp_path).execute("add", {"a": bad, "b": 1})


def test_chaos_args_not_a_dict(tmp_path):
    c = core(tmp_path)
    for junk in [None, [], "str", 5, [("a", 1)]]:
        with pytest.raises(ToolRejected):
            c.execute("add", junk)


def test_chaos_tool_name_not_a_string(tmp_path):
    c = core(tmp_path)
    for junk in [None, 5, ["add"], {"x": 1}, b"add"]:
        with pytest.raises(ToolRejected):
            c.execute(junk, {})


def test_chaos_path_attack_battery(tmp_path):
    c = core(tmp_path)
    attacks = ["..", "../x", "..\\..\\Windows\\win.ini", "a/../../x", "/etc/passwd",
               "C:\\Windows\\win.ini", "ok.txt\x00.png", "\\\\server\\share\\x"]
    for p in attacks:
        with pytest.raises(ToolRejected):
            c.execute("read_text", {"path": p})


def test_chaos_symlink_escape(tmp_path):
    outside = tmp_path.parent / (tmp_path.name + "_outside"); outside.mkdir()
    (outside / "secret.txt").write_text("S", encoding="utf-8")
    link = tmp_path / "lnk"
    try:
        os.symlink(outside, link, target_is_directory=True)
    except (OSError, NotImplementedError):
        pytest.skip("symlink privilege unavailable")
    with pytest.raises(ToolRejected) as e:
        core(tmp_path).execute("read_text", {"path": "lnk/secret.txt"})
    assert e.value.code == "PATH_TRAVERSAL"


def test_chaos_deep_nesting_bomb():
    schema = {"type": "object", "properties": {"x": {"type": "array", "items": {"type": "array"}}}}
    deep = []
    cur = deep
    for _ in range(5000):
        n = []; cur.append(n); cur = n
    c = ToolCore()
    c.register(Tool("t", schema, lambda x: 1))
    assert c.execute("t", {"x": [deep]}) == 1  # shallow schema: must not recurse into free-form depth

    nest = {"type": "array", "items": {"type": "array", "items": {"type": "array", "items": {"type": "string"}}}}
    c.register(Tool("t2", {"type": "object", "properties": {"x": nest}}, lambda x: 1))
    with pytest.raises(ToolRejected):
        c.execute("t2", {"x": [[[5]]]})


def test_chaos_schema_depth_bomb():
    s = {"type": "string"}
    for _ in range(MAX_DEPTH + 5):
        s = {"type": "array", "items": s}
    with pytest.raises(ValueError):
        check_schema(s)


def test_chaos_huge_string_and_null_byte(tmp_path):
    c = core(tmp_path)
    with pytest.raises(ToolRejected) as e:
        c.execute("echo", {"text": "A" * 5000})
    assert e.value.code == "STRING_TOO_LONG"
    with pytest.raises(ToolRejected) as e:
        c.execute("echo", {"text": "a\x00b"})
    assert e.value.code == "NULL_BYTE"


def test_chaos_fuzz_never_crashes_core(tmp_path):
    rnd = random.Random(1)
    c = core(tmp_path)
    pool = [None, 1, 1.5, "s", True, [], {}, {"a": 1}, {"a": "x", "b": None}, {"text": 5}, {"path": ["x"]}]
    for _ in range(3000):
        try:
            c.execute(rnd.choice(["add", "echo", "read_text", "zzz", 7]), rnd.choice(pool))
        except ToolRejected:
            pass
    assert c.depth == 0 and c.state in ("DONE", "REJECTED", "ERROR")


def test_chaos_rejection_latency(tmp_path):
    c = core(tmp_path)
    t = time.perf_counter()
    for _ in range(2000):
        with pytest.raises(ToolRejected):
            c.execute("add", {"a": "x", "b": 1})
    per_ms = (time.perf_counter() - t) * 1000 / 2000
    assert per_ms < 0.5  # spec says ~0.05ms; assert generous 0.5ms ceiling


def test_chaos_budget_not_consumed_by_rejections(tmp_path):
    c = core(tmp_path); c.max_calls = 3
    for _ in range(50):
        with pytest.raises(ToolRejected):
            c.execute("add", {"a": "x", "b": 1})
    assert c.execute("add", {"a": 1, "b": 1}) == 2
