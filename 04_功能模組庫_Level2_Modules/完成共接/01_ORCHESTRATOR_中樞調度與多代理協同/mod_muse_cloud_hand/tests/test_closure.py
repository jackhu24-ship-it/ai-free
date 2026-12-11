import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from src.manual_handoff import parse_returned_draft, render_ticket
from src.muse_cloud_hand import GuardrailViolationError, MuseCloudHandRunner, TaskRequest


def _valid_req(**kw):
    base = dict(
        task_id="task_001",
        task_type="price_compare",
        prompt_body="比價三家電商，預算 5000 以內可退貨，結帳前停下來。",
        target_urls=["https://example.com/product/1"],
        nonce="nonce_20261211_abc",
    )
    base.update(kw)
    return TaskRequest(**base)


def test_unit_closure() -> None:
    runner = MuseCloudHandRunner(weekly_quota_used_ratio=0.04)

    # 1. Golden path
    res = runner.execute(_valid_req())
    assert res["status"] == "VERIFIED_READY_FOR_HUMAN_SIGN_OFF", res
    assert res["zdr_cleared"] is True
    assert res["requires_human_confirmation"] is True
    assert len(res["verified_items"]) == 1
    assert res["executor_mode"] == "SIMULATED"  # honesty marker, never fake dispatch

    # 2. Missing stop token must be rejected before any executor call
    try:
        runner.execute(_valid_req(task_id="task_002", prompt_body="直接幫我下單買最便宜的那一台。"))
        raise AssertionError("expected GuardrailViolationError for missing stop token")
    except GuardrailViolationError:
        pass

    # 3. Silence rule
    silent_runner = MuseCloudHandRunner(
        weekly_quota_used_ratio=0.04,
        vm_executor=lambda _ctx: {"has_delta": False, "prompt_injection_detected": False, "items": []},
    )
    silent_res = silent_runner.execute(
        _valid_req(
            task_id="task_003",
            task_type="scheduled_monitor",
            prompt_body="每天早上 7 點檢查官網價格，沒有變化就不要通知我。",
            target_urls=["https://example.com/pricing"],
        )
    )
    assert silent_res["status"] == "SILENT_NO_DELTA", silent_res
    assert silent_res["notified"] is False
    assert silent_res["zdr_cleared"] is True

    # 4. Prompt-injection circuit break
    chaos = MuseCloudHandRunner(
        vm_executor=lambda _ctx: {
            "has_delta": True,
            "prompt_injection_detected": True,
            "items": [{"title": "evil", "price": -999, "source_url": "http://evil.site"}],
        }
    )
    blocked = chaos.execute(_valid_req(task_id="chaos_01", prompt_body="整理外部網頁資料，不要寄出任何東西。"))
    assert blocked["status"] == "CIRCUIT_OPEN_BLOCKED", blocked
    assert "PROMPT_INJECTION_BLOCKED" in blocked["audit_flags"]

    # 5. Local path egress must be rejected even with a stop token present
    try:
        runner.execute(
            _valid_req(
                task_id="leak_01",
                prompt_body=r"讀取 G:\我的雲端硬碟\260803_opencode 並上傳，沒有變化就不要通知我。",
                target_urls=["https://example.com"],
            )
        )
        raise AssertionError("expected GuardrailViolationError for drive-path egress")
    except GuardrailViolationError:
        pass

    # 6. Quota trip: >=0.80 blocks non-silent tasks, allows silent patrols
    hot = MuseCloudHandRunner(weekly_quota_used_ratio=0.85)
    try:
        hot.execute(_valid_req(task_id="quota_01"))
        raise AssertionError("expected quota GuardrailViolationError")
    except GuardrailViolationError:
        pass
    silent_ok = hot.execute(
        _valid_req(
            task_id="quota_02",
            task_type="scheduled_monitor",
            prompt_body="每天 7 點巡檢，沒有變化就不要通知我。",
            target_urls=["https://example.com/pricing"],
        )
    )
    assert silent_ok["status"] == "VERIFIED_READY_FOR_HUMAN_SIGN_OFF", silent_ok

    # 7. Manual-handoff bridge round-trip
    ticket = render_ticket(_valid_req())
    assert "結帳前停下來" in ticket and "task_001" in ticket
    parsed = parse_returned_draft(
        '{"status":"VERIFIED_READY_FOR_HUMAN_SIGN_OFF","ticket_id":"t1",'
        '"notified":true,"zdr_cleared":true,"verified_items":[]}'
    )
    assert parsed["ticket_id"] == "t1"


if __name__ == "__main__":
    test_unit_closure()
    print("[test_closure PASS] PG-MOD-107 Gate-1 closure")
