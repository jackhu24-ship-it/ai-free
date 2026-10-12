# -*- coding: utf-8 -*-
"""Rule 26 Stage 2 chaos quenching: pg-telemetry"""
import sys, os, random, struct, time
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
from tools.phantom_grid_telemetry.phantom_grid_telemetry import (
    RingBuffer, Ingestor, pack_frame, unpack_frame, benchmark)


def test_chaos_random_garbage_never_crashes():
    rnd = random.Random(7)
    i = Ingestor(64)
    for _ in range(5000):
        raw = bytes(rnd.getrandbits(8) for _ in range(rnd.randint(0, 90)))
        i.ingest_raw(raw)  # must not raise
    assert i.stats()["accepted"] + i.stats()["crc_errors"] <= 5000


def test_chaos_bitflip_every_position_detected():
    raw = pack_frame(0x1ABCDE, 123456789, bytes(range(32)))
    undetected = 0
    for pos in range(len(raw)):
        for bit in range(8):
            b = bytearray(raw)
            b[pos] ^= 1 << bit
            try:
                unpack_frame(bytes(b))
                undetected += 1
            except ValueError:
                pass
    assert undetected == 0


def test_chaos_dlc_tamper_with_valid_crc():
    # forge a frame whose DLC lies but CRC is recomputed -> must still be rejected
    from tools.phantom_grid_telemetry.phantom_grid_telemetry import crc16_ccitt, _HDR
    body = _HDR.pack(1, 1, 50) + b"abc"
    raw = body + struct.pack("<H", crc16_ccitt(body))
    with pytest.raises(ValueError):
        unpack_frame(raw)


def test_chaos_max_u64_timestamp_and_id_mask():
    raw = pack_frame(0xFFFFFFFF, 2**64 - 1, b"")
    cid, ts, p = unpack_frame(raw)
    assert cid == 0x1FFFFFFF and ts == 2**64 - 1 and p == b""


def test_chaos_ring_wraparound_million():
    r = RingBuffer(1024, overwrite=True)
    for i in range(1_000_000):
        r.push(i)
    got = r.drain()
    assert got == list(range(1_000_000 - 1024, 1_000_000))


def test_chaos_interleaved_push_pop_order():
    r = RingBuffer(8)
    expect, nxt = [], 0
    rnd = random.Random(3)
    for _ in range(20000):
        if rnd.random() < 0.55:
            if r.push(nxt):
                expect.append(nxt)
            nxt += 1
        else:
            v = r.pop()
            if v is not None:
                assert v == expect.pop(0)
    assert len(r) == len(expect)


def test_chaos_timestamp_storm_stays_monotonic():
    i = Ingestor(1 << 12, overwrite=True)
    rnd = random.Random(11)
    for _ in range(3000):
        i.ingest_raw(pack_frame(1, rnd.randint(0, 1000), b"x"))
    ts = [x[1] for x in i.ring.drain()]
    assert all(b > a for a, b in zip(ts, ts[1:]))


def test_chaos_throughput_floor():
    r = benchmark(100000)
    assert r["fps"] > 20000  # conservative floor for pure Python


def test_chaos_overflow_no_negative_len():
    r = RingBuffer(2)
    for i in range(100):
        r.push(i)
    assert 0 <= len(r) <= 2
