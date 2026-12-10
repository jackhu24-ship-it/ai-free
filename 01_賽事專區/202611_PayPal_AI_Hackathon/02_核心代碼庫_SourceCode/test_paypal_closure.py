# -*- coding: utf-8 -*-
"""
PayPal AI Hackathon 2026 :: Step 2 三大閉環整合單元測試 (test_paypal_closure.py)
"""
import sys
import os
import gc
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

current_dir = Path(__file__).resolve().parent
if str(current_dir) not in sys.path:
    sys.path.insert(0, str(current_dir))

from paypal_client import PayPalAPIClient
from dvp_agent_settlement import (
    DvPSettlementEngine,
    DvPState,
    TransactionProposal,
)
from paypal_ai_agent_runner import PayPalAIAgentRunner


def run_closure_tests():
    print("=" * 70)
    print("💳 PAYPAL AI HACKATHON 2026 :: STEP 2 三大閉環單元測試開始")
    print("=" * 70)

    client = PayPalAPIClient()

    # [閉環 1: PayPal REST API v2 Token, Create, Capture]
    print("\n[*] 執行閉環 1: PayPal REST API v2 授權、訂單與捕獲驗收...")
    token = client.get_access_token()
    assert token.startswith("A21AA"), "OAuth2 Token 格式不合規"
    
    order = client.create_order(amount_usd=25.0, agent_id="AGENT_TEST_01")
    assert order["status"] == "CREATED"
    assert "id" in order and order["id"].startswith("PAYPAL-ORD-")
    
    capture = client.capture_order(order["id"])
    assert capture["status"] == "COMPLETED"
    print(f"  ✓ [PASS] PayPal API 訂單已創建並捕獲: {order['id']}")

    # [閉環 2: DvP 原子結算與 Nonce 防重放防禦]
    print("\n[*] 執行閉環 2: DvP 原子結算與 Nonce 防重放驗收...")
    engine = DvPSettlementEngine(paypal_client=client)
    prop = TransactionProposal(
        tx_id="TX_TEST_001",
        buyer_agent_id="BUYER_AGENT_A",
        seller_agent_id="SELLER_AGENT_B",
        asset_id="ASSET_TOKEN_100",
        asset_amount=100.0,
        price_usd=50.0,
        nonce=12345678,
    )
    receipt = engine.execute_dvp_settlement(prop)
    assert receipt.state == DvPState.ZDR_PURGED_DISPATCHED
    assert receipt.zdr_residual_mb == 0.000000
    assert len(receipt.audit_hash) == 64

    # 注入重放攻擊 (相同 Nonce)
    replay_blocked = False
    try:
        engine.execute_dvp_settlement(prop)
    except ValueError:
        replay_blocked = True
    assert replay_blocked, "Nonce 重放攻擊未被攔截"
    print("  ✓ [PASS] DvP 交易原子完成，重放攻擊成功攔截，ZDR 殘留 0.00 MB。")

    # [閉環 3: AI Agent 意圖驅動端到端測試]
    print("\n[*] 執行閉環 3: AI Agent 自然語言意圖端到端清結算...")
    agent = PayPalAIAgentRunner()
    rec_ai = agent.process_natural_language_intent("Purchase 10 Compute Credits at $12.50 USD")
    assert rec_ai.net_conservation_verified is True
    print(f"  ✓ [PASS] AI 代理人自主清結算完成，審計雜湊: {rec_ai.audit_hash[:16]}...")

    print("\n" + "=" * 70)
    print("🎉 PAYPAL AI HACKATHON 2026 :: 核心代碼閉環 100% 全部通過！")
    print("=" * 70)


if __name__ == "__main__":
    run_closure_tests()
