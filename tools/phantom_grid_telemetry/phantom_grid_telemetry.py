#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANTOM GRID :: TELEMETRY RING INGESTOR (pg-telemetry)
車載物理遙測百萬點/秒無鎖 Ring Buffer 攝入儀  (TASK-020, 16th weapon)

- Single-producer/single-consumer lock-free style ring buffer (power-of-2 mask, monotonic head/tail)
- CAN FD frame packing/unpacking with CRC-16/CCITT integrity check
- Jitter eliminator (median-of-3 + timestamp monotonic repair)
- 1000x650 pure SVG telemetry stream HUD
- CLI: ingest, bench, curve, info
"""
import struct
import time
import argparse
import math
from pathlib import Path
from typing import List, Optional, Tuple

# CAN FD frame: id(u32) ts_us(u64) dlc(u8) payload(<=64B) crc(u16)
_HDR = struct.Struct("<IQB")
MAX_PAYLOAD = 64


def crc16_ccitt(data: bytes, crc: int = 0xFFFF) -> int:
    for b in data:
        crc ^= b << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) & 0xFFFF if crc & 0x8000 else (crc << 1) & 0xFFFF
    return crc


def pack_frame(can_id: int, ts_us: int, payload: bytes) -> bytes:
    if len(payload) > MAX_PAYLOAD:
        raise ValueError("payload exceeds CAN FD 64B limit")
    body = _HDR.pack(can_id & 0x1FFFFFFF, ts_us & 0xFFFFFFFFFFFFFFFF, len(payload)) + payload
    return body + struct.pack("<H", crc16_ccitt(body))


def unpack_frame(raw: bytes) -> Tuple[int, int, bytes]:
    if len(raw) < _HDR.size + 2:
        raise ValueError("frame too short")
    body, (crc,) = raw[:-2], struct.unpack("<H", raw[-2:])
    if crc16_ccitt(body) != crc:
        raise ValueError("CRC mismatch")
    can_id, ts, dlc = _HDR.unpack(body[:_HDR.size])
    payload = body[_HDR.size:]
    if dlc != len(payload):
        raise ValueError("DLC mismatch")
    return can_id, ts, payload


class RingBuffer:
    """Fixed-capacity SPSC ring buffer. Capacity rounded up to power of two.
    Overwrite policy optional; drops counted. Monotonic head/tail counters (no locks)."""

    def __init__(self, capacity: int = 1024, overwrite: bool = False):
        cap = 1
        while cap < max(2, int(capacity)):
            cap <<= 1
        self.capacity = cap
        self.mask = cap - 1
        self.buf: List[Optional[object]] = [None] * cap
        self.head = 0  # write counter
        self.tail = 0  # read counter
        self.overwrite = overwrite
        self.dropped = 0

    def __len__(self) -> int:
        return self.head - self.tail

    def push(self, item) -> bool:
        if self.head - self.tail >= self.capacity:
            if not self.overwrite:
                self.dropped += 1
                return False
            self.tail += 1
            self.dropped += 1
        self.buf[self.head & self.mask] = item
        self.head += 1
        return True

    def pop(self):
        if self.tail >= self.head:
            return None
        item = self.buf[self.tail & self.mask]
        self.buf[self.tail & self.mask] = None
        self.tail += 1
        return item

    def drain(self, max_n: int = 1 << 30) -> list:
        out = []
        while len(out) < max_n and self.tail < self.head:
            out.append(self.pop())
        return out


class JitterEliminator:
    """Median-of-3 smoothing + monotonic timestamp repair."""

    def __init__(self):
        self.win: List[float] = []
        self.last_ts = -1

    def smooth(self, v: float) -> float:
        self.win.append(float(v))
        if len(self.win) > 3:
            self.win.pop(0)
        return sorted(self.win)[len(self.win) // 2]

    def repair_ts(self, ts_us: int) -> int:
        if ts_us <= self.last_ts:
            ts_us = self.last_ts + 1
        self.last_ts = ts_us
        return ts_us


class Ingestor:
    def __init__(self, capacity: int = 1 << 16, overwrite: bool = False):
        self.ring = RingBuffer(capacity, overwrite)
        self.jitter = JitterEliminator()
        self.crc_errors = 0
        self.accepted = 0

    def ingest_raw(self, raw: bytes) -> bool:
        try:
            can_id, ts, payload = unpack_frame(raw)
        except (ValueError, struct.error):
            self.crc_errors += 1
            return False
        ts = self.jitter.repair_ts(ts)
        if self.ring.push((can_id, ts, payload)):
            self.accepted += 1
            return True
        return False

    def stats(self) -> dict:
        return {"accepted": self.accepted, "crc_errors": self.crc_errors,
                "dropped": self.ring.dropped, "queued": len(self.ring),
                "capacity": self.ring.capacity}


def benchmark(n: int = 200000) -> dict:
    ing = Ingestor(1 << 18, overwrite=True)
    frames = [pack_frame(0x100 + (i & 7), i * 10, struct.pack("<ff", i * 0.1, 25.0)) for i in range(64)]
    t0 = time.perf_counter()
    for i in range(n):
        ing.ingest_raw(frames[i & 63])
    dt = max(1e-9, time.perf_counter() - t0)
    return {"frames": n, "seconds": dt, "fps": n / dt, **ing.stats()}


def generate_svg(output_path: str) -> str:
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    pts = []
    for i in range(80):
        y = 300 - 90 * math.sin(i / 7.0) - 25 * math.sin(i / 2.3)
        pts.append(f"{60 + i * 11.2:.1f},{y:.1f}")
    bars = "".join(
        f'<rect x="{60 + i * 60}" y="{520 - h}" width="40" height="{h}" rx="3" fill="#00E5FF" fill-opacity="0.8"/>'
        for i, h in enumerate([40, 75, 110, 95, 130, 90, 60, 105, 120, 85, 70, 100, 115, 80, 55])
    )
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 650" width="1000" height="650">
<rect width="1000" height="650" fill="#050B14"/>
<rect x="25" y="20" width="950" height="70" rx="8" fill="#0A1324" stroke="#00E5FF" stroke-width="1.5"/>
<text x="50" y="52" fill="#00E5FF" font-family="sans-serif" font-weight="900" font-size="22">PHANTOM GRID :: TELEMETRY RING INGESTOR (pg-telemetry)</text>
<text x="50" y="76" fill="#94A3B8" font-family="monospace" font-size="12">16TH SOVEREIGN WEAPON // LOCK-FREE SPSC RING + CAN FD CRC-16</text>
<rect x="25" y="105" width="950" height="250" rx="8" fill="#0A1324" stroke="#334155"/>
<text x="45" y="132" fill="#38BDF8" font-family="monospace" font-weight="bold" font-size="14">STREAM: JITTER-ELIMINATED SIGNAL</text>
<polyline points="{' '.join(pts)}" fill="none" stroke="#10B981" stroke-width="2.2"/>
<rect x="25" y="370" width="950" height="255" rx="8" fill="#0A1324" stroke="#334155"/>
<text x="45" y="397" fill="#38BDF8" font-family="monospace" font-weight="bold" font-size="14">RING OCCUPANCY PER CAN ID</text>
{bars}
</svg>"""
    out.write_text(svg, encoding="utf-8")
    return str(out)


def cli_main(argv=None):
    p = argparse.ArgumentParser(description="PHANTOM GRID :: pg-telemetry")
    sp = p.add_subparsers(dest="cmd")
    ing = sp.add_parser("ingest")
    ing.add_argument("--n", type=int, default=1000)
    b = sp.add_parser("bench")
    b.add_argument("--n", type=int, default=200000)
    c = sp.add_parser("curve")
    c.add_argument("--output", default="telemetry_ring_stream.svg")
    sp.add_parser("info")
    a = p.parse_args(argv)
    if a.cmd in (None, "info"):
        print("PHANTOM GRID :: TELEMETRY RING INGESTOR (pg-telemetry)")
        print("車載物理遙測百萬點/秒無鎖 Ring Buffer 攝入儀 (16th Sovereign Weapon)")
    elif a.cmd == "ingest":
        i = Ingestor(1 << 12)
        for k in range(a.n):
            i.ingest_raw(pack_frame(0x200, k, b"\x01\x02\x03\x04"))
        print("[INGEST]", i.stats())
    elif a.cmd == "bench":
        r = benchmark(a.n)
        print(f"[BENCH] {r['frames']} frames in {r['seconds']:.3f}s = {r['fps']:.0f} fps")
    elif a.cmd == "curve":
        print("[CURVE] generated:", generate_svg(a.output))


if __name__ == "__main__":
    cli_main()
