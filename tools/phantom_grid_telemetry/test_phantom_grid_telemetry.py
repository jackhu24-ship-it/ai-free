# -*- coding: utf-8 -*-
import sys, subprocess, struct
from pathlib import Path
import pytest

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent.parent))
from tools.phantom_grid_telemetry.phantom_grid_telemetry import (
    RingBuffer, pack_frame, unpack_frame, crc16_ccitt, Ingestor,
    JitterEliminator, generate_svg, benchmark)


def test_crc_known_vector():
    assert crc16_ccitt(b"123456789") == 0x29B1


def test_frame_roundtrip():
    raw = pack_frame(0x123, 999, b"hello")
    assert unpack_frame(raw) == (0x123, 999, b"hello")


def test_frame_crc_detects_corruption():
    raw = bytearray(pack_frame(1, 1, b"abc"))
    raw[5] ^= 0xFF
    with pytest.raises(ValueError):
        unpack_frame(bytes(raw))


def test_frame_too_large():
    with pytest.raises(ValueError):
        pack_frame(1, 1, b"x" * 65)


def test_frame_too_short():
    with pytest.raises(ValueError):
        unpack_frame(b"\x00")


def test_ring_power_of_two():
    assert RingBuffer(100).capacity == 128
    assert RingBuffer(0).capacity == 2


def test_ring_fifo():
    r = RingBuffer(8)
    for i in range(5):
        r.push(i)
    assert r.drain() == [0, 1, 2, 3, 4]
    assert r.pop() is None


def test_ring_full_drops():
    r = RingBuffer(4)
    assert all(r.push(i) for i in range(4))
    assert not r.push(99)
    assert r.dropped == 1


def test_ring_overwrite():
    r = RingBuffer(4, overwrite=True)
    for i in range(10):
        r.push(i)
    assert r.drain() == [6, 7, 8, 9]
    assert r.dropped == 6


def test_jitter_median_and_ts():
    j = JitterEliminator()
    j.smooth(1); j.smooth(100)
    assert j.smooth(2) == 2
    assert j.repair_ts(10) == 10
    assert j.repair_ts(5) == 11


def test_ingestor_counts_crc_errors():
    i = Ingestor(16)
    assert i.ingest_raw(pack_frame(1, 1, b"a"))
    assert not i.ingest_raw(b"garbage-bytes-here")
    s = i.stats()
    assert s["accepted"] == 1 and s["crc_errors"] == 1


def test_svg(tmp_path):
    p = generate_svg(str(tmp_path / "t.svg"))
    assert "pg-telemetry" in Path(p).read_text(encoding="utf-8")


def test_benchmark_small():
    r = benchmark(5000)
    assert r["accepted"] == 5000 and r["fps"] > 0


def test_cli_info():
    out = subprocess.run([sys.executable, "-X", "utf8", str(D / "phantom_grid_telemetry.py"), "info"],
                         capture_output=True, text=True, encoding="utf-8", errors="replace", check=True)
    assert "pg-telemetry" in out.stdout
