"""用 Z3 對「真實的」狀態機轉移表（runner.TRANSITIONS）做形式化檢查。

誠實界線：
- 證明對象是「從 runner.py 讀出的轉移表所建的模型」，不是 Python 執行行為本身；
  模型與代碼的連結靠 tests 內的差分測試與變異測試。
- 狀態空間有限（8 狀態），最短路徑 <= 7 步，故 k=8 的展開對可達性是完備的，不是抽樣。
- 未涵蓋：GPU/Rust 記憶體安全、ZDR、時間性質。
- 本機無 Lean，這裡不做任何 Lean 宣稱。
"""
import sys
from pathlib import Path

import z3

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "track_a_runner"))
from runner import TRANSITIONS, State  # noqa: E402

ORDER = list(State)
IDX = {s: i for i, s in enumerate(ORDER)}


def _edges(table):
    return [(IDX[a], IDX[b]) for a, bs in table.items() for b in bs]


def _trans(edges, s, t):
    return z3.Or([z3.And(s == a, t == b) for a, b in edges]) if edges else z3.BoolVal(False)


def _sat(*constraints):
    sol = z3.Solver()
    sol.add(*constraints)
    r = sol.check()
    return r == z3.sat, (sol.model() if r == z3.sat else None)


def _path_exists(edges, src, dst, avoid=(), k=len(ORDER)):
    """src 到 dst 是否存在長度 <= k 且全程避開 avoid 狀態的路徑。"""
    xs = [z3.Int(f"x{i}") for i in range(k + 1)]
    cs = [xs[0] == IDX[src]]
    for x in xs:
        cs += [x >= 0, x < len(ORDER)] + [x != IDX[a] for a in avoid]
    for i in range(k):
        cs.append(z3.Or(_trans(edges, xs[i], xs[i + 1]), xs[i] == xs[i + 1]))  # 允許停留
    cs.append(xs[k] == IDX[dst])
    return _sat(*cs)[0]


def check_all(table=None) -> dict:
    """回傳 {性質名: True(已證明) | False(找到反例)}。"""
    e = _edges(TRANSITIONS if table is None else table)
    s, t = z3.Int("s"), z3.Int("t")
    dom = [s >= 0, s < len(ORDER), t >= 0, t < len(ORDER)]
    I = IDX
    res = {}
    # 單步性質：找「違反」的轉移，無解即證明
    res["P1_dispatch_only_from_audit"] = not _sat(*dom, _trans(e, s, t), t == I[State.DISPATCHED], s != I[State.AUDIT_GATE])[0]
    res["P2_computing_only_from_spec_first"] = not _sat(*dom, _trans(e, s, t), t == I[State.COMPUTING], s != I[State.SPEC_FIRST])[0]
    res["P3_error_exits_only_to_spec_first"] = not _sat(*dom, _trans(e, s, t), s == I[State.ERROR_CIRCUIT_BREAKER], t != I[State.SPEC_FIRST])[0]
    res["P4_no_deadlock"] = all(_sat(*dom, s == i, _trans(e, s, t))[0] for i in range(len(ORDER)))
    # 路徑性質（k=8 對 8 狀態圖是完備的）
    res["P5_all_states_reachable_from_standby"] = all(_path_exists(e, State.STANDBY, x) for x in State)
    res["P6_all_states_can_return_to_standby"] = all(_path_exists(e, x, State.STANDBY) for x in State)
    res["P7_no_dispatch_without_testing_gate"] = not _path_exists(e, State.STANDBY, State.DISPATCHED, avoid=[State.TESTING_GATE])
    res["P8_no_dispatch_without_audit_gate"] = not _path_exists(e, State.STANDBY, State.DISPATCHED, avoid=[State.AUDIT_GATE])
    return res


if __name__ == "__main__":
    out = check_all()
    for k, v in out.items():
        print(("PROVED " if v else "FAILED ") + k)
    raise SystemExit(0 if all(out.values()) else 1)
