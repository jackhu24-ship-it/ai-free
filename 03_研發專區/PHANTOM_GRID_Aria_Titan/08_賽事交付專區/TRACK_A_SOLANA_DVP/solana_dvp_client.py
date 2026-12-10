# -*- coding: utf-8 -*-
"""
PHANTOM GRID :: SOLANA ATOMIC DvP CLIENT RUNNER
賽道: Crypto World's Fair (Colosseum - Solana Track)
專案: PHANTOM GRID :: Solana Atomic DvP Settlement
"""

import sys
import os
import time
import hashlib
import json

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(CURRENT_DIR, "..", ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from pipelines.master_pipeline import SolanaDvPSettlementEngine

def test_dvp_client():
    print("=" * 65)
    print("  ▲ PHANTOM GRID :: SOLANA ATOMIC DvP CLIENT TEST")
    print("=" * 65)

    engine = SolanaDvPSettlementEngine()

    token_amount = 500000
    payment_amount = 12500000
    buyer = "7xKXtg2CW87d97TXJSDpbD5jBkheTqA83TZRuJosgAsU"
    seller = "9WzDXwBbmkg8ZTbNMqUxvQRAyrZzDsGYdLVL9zYtAWWM"
    epoch_ts = time.time()

    # 1. 產生合約承諾證明
    buyer_bytes = hashlib.sha256(buyer.encode()).digest()
    seller_bytes = hashlib.sha256(seller.encode()).digest()
    hasher = hashlib.sha256()
    hasher.update(token_amount.to_bytes(8, "little"))
    hasher.update(payment_amount.to_bytes(8, "little"))
    hasher.update(int(epoch_ts).to_bytes(8, "little"))
    hasher.update(buyer_bytes)
    hasher.update(seller_bytes)
    proof = hasher.digest()

    # 2. 執行原子結算 (雙腿原子確認)
    res = engine.execute_atomic_dvp(
        token_amount=token_amount,
        payment_amount=payment_amount,
        buyer_pubkey=buyer,
        seller_pubkey=seller,
        epoch_timestamp_secs=epoch_ts,
        geodesic_curvature_proof=proof
    )
    print(f"[PASS] DvP 結算成功: Tx Signature: {res['tx_signature']}")
    print(f"  Leg A: {res['leg_a']}")
    print(f"  Leg B: {res['leg_b']}")
    print(f"  結算耗時: {res['latency_ms']:.4f} ms | 時鐘漂移: {res['drift_secs']:.4f} s")
    assert res["status"] == "CONFIRMED_SETTLED"

    # 3. 測試重放防禦攔截
    print("[Testing Replay Protection]")
    try:
        engine.execute_atomic_dvp(
            token_amount=token_amount,
            payment_amount=payment_amount,
            buyer_pubkey=buyer,
            seller_pubkey=seller,
            epoch_timestamp_secs=epoch_ts,
            geodesic_curvature_proof=proof
        )
        assert False, "重放攻擊未被攔截！"
    except ValueError as e:
        print(f"[PASS] 成功攔截重放攻擊: {e}")

    print("=" * 65)
    print("  [ SOLANA DvP CLIENT VERIFICATION 100% GREEN ]")
    print("=" * 65)

if __name__ == "__main__":
    test_dvp_client()
