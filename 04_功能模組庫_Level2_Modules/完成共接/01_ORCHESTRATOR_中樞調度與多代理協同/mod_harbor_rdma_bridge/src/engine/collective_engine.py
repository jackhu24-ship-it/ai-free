# -*- coding: utf-8 -*-
"""
PHANToM Grid - PG-MOD-104-HARBOR-RDMA-BRIDGE
Track B1: True ring reduce-scatter plus all-gather over deterministic fp32 lanes.
Pure ASCII compliant (Section 3.4.24).
"""
from __future__ import annotations

import math
import struct
import time
from typing import Any, Dict, List, Sequence, Tuple

from src.kernels.rdma_fabric_kernel import FabricIngressError, MAX_RANKS


def _fp32(value: float) -> float:
    return struct.unpack("f", struct.pack("f", value))[0]


class RingCollectiveEngine:
    """Implements the classic ring all-reduce without any third-party dependency.

    Every addition is rounded back to IEEE-754 binary32 so that the arithmetic
    order is explicit and the result is bit-identical across repeated runs.
    """

    def __init__(self) -> None:
        self.rounds = 0

    def allreduce(
        self, buffers: Sequence[Sequence[float]]
    ) -> Tuple[List[float], List[float], Dict[str, Any]]:
        ranks = len(buffers)
        if ranks < 2 or ranks > MAX_RANKS:
            raise FabricIngressError("Ring collective needs 2..%d ranks." % MAX_RANKS)
        length = len(buffers[0])
        if length < ranks or length % ranks != 0:
            raise FabricIngressError(
                "Vector length must be a non-zero multiple of the rank count."
            )
        for buf in buffers:
            if len(buf) != length:
                raise FabricIngressError("Ragged rank buffer rejected.")
            for val in buf:
                if not math.isfinite(val):
                    raise FabricIngressError("Non-finite collective operand rejected.")

        chunk = length // ranks
        work = [[_fp32(float(v)) for v in buf] for buf in buffers]
        t0 = time.perf_counter()

        # Reduce-scatter: ranks-1 steps, each rank forwards one full chunk.
        for step in range(ranks - 1):
            sends = []
            for r in range(ranks):
                s_idx = (r - step) % ranks
                sends.append(work[r][s_idx * chunk : (s_idx + 1) * chunk])
            for r in range(ranks):
                recv = sends[(r - 1) % ranks]
                t_idx = (r - step - 1) % ranks
                base = t_idx * chunk
                seg = work[r]
                for j in range(chunk):
                    seg[base + j] = _fp32(seg[base + j] + recv[j])

        # All-gather: ranks-1 steps, propagate the fully reduced chunks.
        for step in range(ranks - 1):
            sends = []
            for r in range(ranks):
                s_idx = (r - step + 1) % ranks
                sends.append(list(work[r][s_idx * chunk : (s_idx + 1) * chunk]))
            for r in range(ranks):
                t_idx = (r - step) % ranks
                work[r][t_idx * chunk : (t_idx + 1) * chunk] = list(sends[(r - 1) % ranks])

        reduced = work[0]
        for r in range(1, ranks):
            if work[r] != reduced:
                raise RuntimeError("Ring all-reduce rank divergence detected.")

        mean = [round(v / ranks, 6) for v in reduced]
        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 6)
        self.rounds += 1
        return reduced, mean, {
            "ranks": ranks,
            "vector_len": length,
            "chunk_len": chunk,
            "hops": 2 * (ranks - 1),
            "sim_elapsed_ms": elapsed_ms,
            "total_bytes": length * ranks * 4,
        }

    def all_gather(self, buffers: Sequence[Sequence[float]]) -> List[float]:
        out: List[float] = []
        for buf in buffers:
            out.extend(_fp32(float(v)) for v in buf)
        return out

    def broadcast(self, buffers: Sequence[Sequence[float]]) -> List[float]:
        if not buffers:
            raise FabricIngressError("Broadcast requires at least one rank buffer.")
        return [_fp32(float(v)) for v in buffers[0]]
