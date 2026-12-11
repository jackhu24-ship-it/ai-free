import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from src.agent_member import AgentRoster, make_qiuqiu_member
from src.muse_cloud_hand import MuseCloudHandRunner, TaskRequest
from tests.test_closure import _valid_req


def test_agent_member() -> None:
    # Roster registration of 球球 as a Tier-2 swarm member
    roster = AgentRoster.with_qiuqiu(
        runner=MuseCloudHandRunner(weekly_quota_used_ratio=0.04, executor_mode="MANUAL_HANDOFF")
    )
    members = roster.list_members()
    assert len(members) == 1, members
    card = members[0]
    assert card["display_name"] == "球球", card
    assert card["tier"] == 2
    assert "scheduled_monitor" in card["capabilities"]
    assert "price_compare" in card["capabilities"]

    # Duplicate registration must be rejected
    qiuqiu = roster.get(card["agent_id"])
    try:
        roster.register(qiuqiu)
        raise AssertionError("duplicate agent registration should fail")
    except ValueError:
        pass

    # Async dispatch path (simulated executor under the hood)
    res = roster.dispatch(card["agent_id"], _valid_req(task_id="agent_01")).result(timeout=5)
    assert res["status"] == "VERIFIED_READY_FOR_HUMAN_SIGN_OFF", res
    assert res["zdr_cleared"] is True

    # Manual-handoff path: prepare ticket, then ingest 球球's returned draft
    ticket, ticket_id = qiuqiu.prepare_ticket(
        _valid_req(task_id="agent_02", prompt_body="每天 7 點巡檢價格，沒有變化就不要通知我。")
    )
    assert "沒有變化就不要通知我" in ticket
    assert qiuqiu.health()["pending_tickets"] == 1

    returned = json.dumps({
        "status": "VERIFIED_READY_FOR_HUMAN_SIGN_OFF",
        "ticket_id": ticket_id,
        "notified": True,
        "verified_items": [
            {"title": "巡檢項目", "price": 3200, "refundable": True,
             "source_url": "https://example.com/product/1"}
        ],
        "requires_human_confirmation": True,
        "audit_flags": [],
        "zdr_cleared": True,
        "timestamp": 1796955240,
    })
    governed = qiuqiu.ingest_returned_draft("agent_02", returned)
    assert governed["status"] == "VERIFIED_READY_FOR_HUMAN_SIGN_OFF", governed
    assert governed["zdr_cleared"] is True
    assert qiuqiu.health()["pending_tickets"] == 0

    # Tampered returned draft (injection flag) must circuit-break at governance
    _ticket, ticket_id2 = qiuqiu.prepare_ticket(_valid_req(task_id="agent_03"))
    evil = json.dumps({
        "status": "CIRCUIT_OPEN_BLOCKED",
        "ticket_id": ticket_id2,
        "notified": False,
        "verified_items": [],
        "requires_human_confirmation": True,
        "audit_flags": ["PROMPT_INJECTION_BLOCKED"],
        "zdr_cleared": True,
        "timestamp": 1796955240,
    })
    blocked = qiuqiu.ingest_returned_draft("agent_03", evil)
    assert blocked["status"] == "CIRCUIT_OPEN_BLOCKED", blocked

    qiuqiu.shutdown()


if __name__ == "__main__":
    test_agent_member()
    print("[test_agent_member PASS] 球球 roster + dispatch + manual-handoff ingest")
