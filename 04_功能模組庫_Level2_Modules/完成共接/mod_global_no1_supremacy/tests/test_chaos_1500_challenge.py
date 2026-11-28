"""1,500 輪混沌：隨機狀態轉移 + 隨機顯存 + 隨機緩衝，不變量必須恆成立。"""
import os
import random

from circuit_breaker import CircuitBreakerTripped, check_vram
from runner import IllegalTransition, State, StateMachine
from zdr_destroyer import zdr_destroy

ROUNDS = 1500


def test_chaos_1500():
    rng = random.Random(20261021)
    states = list(State)
    for _ in range(ROUNDS):
        sm = StateMachine()
        for _ in range(rng.randint(1, 12)):
            try:
                sm.go(rng.choice(states))
            except IllegalTransition:
                pass
            assert sm.state in State
        used = rng.uniform(0, 80)
        try:
            check_vram(used)
            assert used <= 50.0
        except CircuitBreakerTripped:
            assert used > 50.0
        assert zdr_destroy(bytearray(os.urandom(rng.randint(0, 2048)))) == 0
