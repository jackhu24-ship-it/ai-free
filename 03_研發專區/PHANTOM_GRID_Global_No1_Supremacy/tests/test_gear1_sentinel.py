import sys
from datetime import date
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "02_SourceCode" / "track_b_core" / "gear1_sentinel_radar"))
from mail_firewall import check_recipient  # noqa: E402
from radar_watcher import evaluate, level  # noqa: E402


@pytest.mark.parametrize("addr", ["no-reply@devpost.com", "NO-REPLY@lablab.ai", " noreply@x.com ",
                                  "LabLab <no-reply@lablab.ai>", "mailer-daemon@googlemail.com"])
def test_blocks_noreply(addr):
    assert check_recipient(addr)["blocked"] is True


def test_allows_support():
    assert check_recipient("support@devpost.com")["blocked"] is False


@pytest.mark.parametrize("addr", ["", "abc", "a@b", "@x.com", "a b@x.com"])
def test_invalid_blocked(addr):
    assert check_recipient(addr)["reason"] == "invalid_address"


def test_advice_for_known_domains():
    assert "留言" in check_recipient("no-reply@devpost.com")["advice"]
    assert "Discord" in check_recipient("no-reply@lablab.ai")["advice"]


@pytest.mark.parametrize("d,exp", [(-1, "EXPIRED"), (0, "URGENT"), (3, "URGENT"), (4, "WARN"), (7, "WARN"), (8, "OK")])
def test_levels(d, exp):
    assert level(d) == exp


def test_evaluate_and_failsafe():
    r = evaluate([{"name": "A", "deadline": "2026-11-03"}, {"name": "B", "deadline": "bad"}, {"name": "C"}],
                 date(2026, 10, 21))
    assert r[0]["days_left"] == 13 and r[0]["level"] == "OK"
    assert r[1]["level"] == "URGENT" and r[2]["level"] == "URGENT"
