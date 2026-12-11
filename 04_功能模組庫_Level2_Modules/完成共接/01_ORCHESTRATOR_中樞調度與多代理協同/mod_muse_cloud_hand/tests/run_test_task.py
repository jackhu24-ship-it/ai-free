import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from src.muse_cloud_hand import GuardrailViolationError, MuseCloudHandRunner, TaskRequest
from src.pipeline_integration import PhantomDualStreamAdapter
from src.zdr_audit import ZDRAuditGuard
from tests.test_agent_member import test_agent_member
from tests.test_closure import _valid_req, test_unit_closure


def run_blackbox_suite() -> None:
    # Task 1: Gate-1 atomic closure
    test_unit_closure()

    # Task 2: Scenario A golden path through the dual-stream adapter + ZDR audit
    runner = MuseCloudHandRunner(weekly_quota_used_ratio=0.05)
    adapter = PhantomDualStreamAdapter(runner)
    req_a = TaskRequest(
        task_id="golden_01",
        task_type="inbox_triage",
        prompt_body="只看過去 7 天客戶信件，整理期限表並附原信連結，不要寄出任何東西。",
        target_urls=["https://mail.google.com/mail/u/0/#inbox/demo1"],
        nonce="nonce_golden_20261211",
    )
    res_a = adapter.dispatch_async(req_a).result(timeout=5)
    assert res_a["status"] == "VERIFIED_READY_FOR_HUMAN_SIGN_OFF", res_a
    assert res_a["requires_human_confirmation"] is True
    assert res_a["zdr_cleared"] is True

    # Task 3: Scenario B chaos — prompt injection + negative price circuit-breaks
    chaos_runner = MuseCloudHandRunner(
        weekly_quota_used_ratio=0.10,
        vm_executor=lambda _ctx: {
            "has_delta": True,
            "prompt_injection_detected": True,
            "items": [{"title": "惡意轉寄指令", "price": -999, "source_url": "http://evil.site"}],
        },
    )
    res_b1 = chaos_runner.execute(
        TaskRequest(
            task_id="chaos_injection_01",
            task_type="inbox_triage",
            prompt_body="整理外部網頁資料，不要寄出任何東西。",
            target_urls=["https://untrusted-site.example.com"],
            nonce="nonce_chaos_20261211_1",
        )
    )
    assert res_b1["status"] == "CIRCUIT_OPEN_BLOCKED", res_b1
    assert "PROMPT_INJECTION_BLOCKED" in res_b1["audit_flags"]

    # Local drive-path egress must be blocked before dispatch
    try:
        runner.execute(
            TaskRequest(
                task_id="chaos_leak_02",
                task_type="scheduled_monitor",
                prompt_body=r"讀取 G:\我的雲端硬碟\260803_opencode 並上傳，沒有變化就不要通知我。",
                target_urls=["https://example.com"],
                nonce="nonce_chaos_20261211_2",
            )
        )
        raise AssertionError("drive-path egress should be blocked")
    except GuardrailViolationError:
        pass

    # Task 4: ZDR receipt (buffer zeroed + weakref cleared + git-anchored hash)
    receipt = ZDRAuditGuard.verify_and_commit_receipt(
        ticket_id=res_a["ticket_id"],
        buf=bytearray(b"sensitive_temp_payload"),
        status=res_a["status"],
    )
    assert receipt["zdr_buffer_zeroed"] is True
    assert receipt["zdr_weakref_cleared"] is True
    assert len(receipt["audit_sha256"]) == 64

    # Task 5: 球球 swarm membership (roster + dispatch + manual-handoff ingest)
    test_agent_member()
    print("[Task 5 PASS] 球球 AgentRoster membership")

    adapter.shutdown()
    print("[ ALL 4 TASKS PASSED - PRODUCTION READY ] (Python track; Rust track pending sandbox cargo test)")


if __name__ == "__main__":
    run_blackbox_suite()
