#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANTOM GRID :: SECURE BOOT & OTA SIGNER (pg-firmware)  (TASK-021, 17th weapon)
- Pure-Python Ed25519 (RFC 8032 reference construction) + SHA-256 Root-of-Trust chain
- Binary delta patching (block-match, COPY/INSERT ops) with SHA-256 integrity
- Monotonic anti-rollback counter (UNECE R156-style)
- Pure SVG trust chain topology
- CLI: sign, verify, delta, info
NOTE: reference-grade, NOT constant-time; do not use as a production HSM.
"""
import hashlib
import json
import struct
import argparse
from pathlib import Path
from typing import List, Tuple

# ---------------- Ed25519 (RFC 8032) ----------------
_P = 2 ** 255 - 19
_L = 2 ** 252 + 27742317777372353535851937790883648493
_D = -121665 * pow(121666, _P - 2, _P) % _P
_I = pow(2, (_P - 1) // 4, _P)


def _inv(x): return pow(x, _P - 2, _P)


def _xrecover(y):
    xx = (y * y - 1) * _inv(_D * y * y + 1) % _P
    x = pow(xx, (_P + 3) // 8, _P)
    if (x * x - xx) % _P != 0:
        x = x * _I % _P
    if x % 2 != 0:
        x = _P - x
    return x


_BY = 4 * _inv(5) % _P
_B = (_xrecover(_BY), _BY)


def _add(p, q):
    x1, y1 = p; x2, y2 = q
    t = _D * x1 * x2 * y1 * y2 % _P
    return ((x1 * y2 + x2 * y1) * _inv(1 + t) % _P, (y1 * y2 + x1 * x2) * _inv(1 - t) % _P)


def _mul(p, e):
    r = (0, 1)
    while e:
        if e & 1:
            r = _add(r, p)
        p = _add(p, p)
        e >>= 1
    return r


def _enc(p):
    x, y = p
    return (y | ((x & 1) << 255)).to_bytes(32, "little")


def _dec(s):
    if len(s) != 32:
        raise ValueError("bad point length")
    y = int.from_bytes(s, "little")
    sign = y >> 255
    y &= (1 << 255) - 1
    if y >= _P:
        raise ValueError("bad point")
    x = _xrecover(y)
    if (x & 1) != sign:
        x = _P - x
    pt = (x, y)
    if (-pt[0] * pt[0] + pt[1] * pt[1] - 1 - _D * pt[0] ** 2 * pt[1] ** 2) % _P != 0:
        raise ValueError("point not on curve")
    return pt


def _h(m): return hashlib.sha512(m).digest()


def _clamp(h):
    a = int.from_bytes(h[:32], "little")
    a &= (1 << 254) - 8
    return a | (1 << 254)


def ed25519_public(seed: bytes) -> bytes:
    if len(seed) != 32:
        raise ValueError("seed must be 32 bytes")
    return _enc(_mul(_B, _clamp(_h(seed))))


def ed25519_sign(seed: bytes, msg: bytes) -> bytes:
    h = _h(seed)
    a = _clamp(h)
    pub = _enc(_mul(_B, a))
    r = int.from_bytes(_h(h[32:] + msg), "little") % _L
    R = _enc(_mul(_B, r))
    k = int.from_bytes(_h(R + pub + msg), "little") % _L
    return R + ((r + k * a) % _L).to_bytes(32, "little")


def ed25519_verify(pub: bytes, msg: bytes, sig: bytes) -> bool:
    try:
        if len(sig) != 64 or len(pub) != 32:
            return False
        R = _dec(sig[:32]); A = _dec(pub)
        S = int.from_bytes(sig[32:], "little")
        if S >= _L:
            return False
        k = int.from_bytes(_h(sig[:32] + pub + msg), "little") % _L
        return _mul(_B, S) == _add(R, _mul(A, k))
    except (ValueError, ZeroDivisionError):
        return False


# ---------------- Delta patching ----------------
BLOCK = 16


def make_delta(old: bytes, new: bytes) -> bytes:
    idx = {}
    for i in range(0, max(0, len(old) - BLOCK + 1)):
        idx.setdefault(old[i:i + BLOCK], i)
    ops = []; i = 0; lit = bytearray()
    while i < len(new):
        blk = new[i:i + BLOCK]
        j = idx.get(blk) if len(blk) == BLOCK else None
        if j is not None:
            if lit:
                ops.append(("I", bytes(lit))); lit = bytearray()
            n = BLOCK
            while i + n < len(new) and j + n < len(old) and new[i + n] == old[j + n]:
                n += 1
            ops.append(("C", j, n)); i += n
        else:
            lit.append(new[i]); i += 1
    if lit:
        ops.append(("I", bytes(lit)))
    out = bytearray(b"PGD1" + hashlib.sha256(new).digest())
    for op in ops:
        if op[0] == "C":
            out += b"C" + struct.pack("<II", op[1], op[2])
        else:
            out += b"I" + struct.pack("<I", len(op[1])) + op[1]
    return bytes(out)


def apply_delta(old: bytes, delta: bytes) -> bytes:
    if delta[:4] != b"PGD1" or len(delta) < 36:
        raise ValueError("bad delta header")
    want = delta[4:36]; p = 36; out = bytearray()
    while p < len(delta):
        t = delta[p:p + 1]; p += 1
        if t == b"C":
            if p + 8 > len(delta): raise ValueError("truncated delta")
            off, n = struct.unpack("<II", delta[p:p + 8]); p += 8
            if off + n > len(old): raise ValueError("copy out of range")
            out += old[off:off + n]
        elif t == b"I":
            if p + 4 > len(delta): raise ValueError("truncated delta")
            (n,) = struct.unpack("<I", delta[p:p + 4]); p += 4
            if p + n > len(delta): raise ValueError("truncated delta")
            out += delta[p:p + n]; p += n
        else:
            raise ValueError("bad delta op")
    if hashlib.sha256(bytes(out)).digest() != want:
        raise ValueError("delta integrity failure")
    return bytes(out)


# ---------------- Signed firmware package ----------------
def sign_firmware(seed: bytes, image: bytes, version: int) -> dict:
    if version < 0 or version >= 2 ** 32:
        raise ValueError("version out of range")
    digest = hashlib.sha256(image).digest()
    msg = struct.pack("<I", version) + digest
    return {"version": version, "sha256": digest.hex(),
            "pubkey": ed25519_public(seed).hex(), "sig": ed25519_sign(seed, msg).hex()}


class SecureBootVerifier:
    """Root-of-Trust pinned pubkey + monotonic anti-rollback counter."""

    def __init__(self, root_pubkey: bytes, min_version: int = 0):
        self.root = bytes(root_pubkey)
        self.counter = int(min_version)

    def verify(self, image: bytes, manifest: dict) -> Tuple[bool, str]:
        try:
            pub = bytes.fromhex(manifest["pubkey"]); sig = bytes.fromhex(manifest["sig"])
            ver = int(manifest["version"]); digest = bytes.fromhex(manifest["sha256"])
        except (KeyError, ValueError, TypeError):
            return False, "MALFORMED_MANIFEST"
        if pub != self.root:
            return False, "UNTRUSTED_SIGNER"
        if hashlib.sha256(image).digest() != digest:
            return False, "IMAGE_HASH_MISMATCH"
        if not (0 <= ver < 2 ** 32):
            return False, "MALFORMED_MANIFEST"
        if not ed25519_verify(pub, struct.pack("<I", ver) + digest, sig):
            return False, "BAD_SIGNATURE"
        if ver <= self.counter:
            return False, f"ROLLBACK_BLOCKED (v{ver} <= counter {self.counter})"
        self.counter = ver
        return True, "OK"


def generate_svg(output_path: str) -> str:
    out = Path(output_path); out.parent.mkdir(parents=True, exist_ok=True)
    nodes = [("HSM ROOT KEY", "Ed25519 pinned"), ("SIGNER", "SHA-256 + sig"),
             ("OTA DELTA", "PGD1 patch"), ("BOOT VERIFY", "RoT chain"), ("COUNTER", "anti-rollback")]
    parts = []
    for i, (t, s) in enumerate(nodes):
        x = 40 + i * 190
        parts.append(f'<rect x="{x}" y="250" width="160" height="110" rx="8" fill="#0A1324" stroke="#00E5FF" stroke-width="1.5"/>'
                     f'<text x="{x + 80}" y="300" fill="#00E5FF" font-family="monospace" font-weight="bold" font-size="14" text-anchor="middle">{t}</text>'
                     f'<text x="{x + 80}" y="328" fill="#94A3B8" font-family="monospace" font-size="11" text-anchor="middle">{s}</text>')
        if i < len(nodes) - 1:
            parts.append(f'<polygon points="{x + 164},305 {x + 184},295 {x + 184},315" fill="#10B981"/>')
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 650" width="1000" height="650">
<rect width="1000" height="650" fill="#050B14"/>
<rect x="25" y="20" width="950" height="70" rx="8" fill="#0A1324" stroke="#00E5FF" stroke-width="1.5"/>
<text x="50" y="52" fill="#00E5FF" font-family="sans-serif" font-weight="900" font-size="22">PHANTOM GRID :: SECURE BOOT &amp; OTA SIGNER (pg-firmware)</text>
<text x="50" y="76" fill="#94A3B8" font-family="monospace" font-size="12">17TH SOVEREIGN WEAPON // ROOT-OF-TRUST CHAIN // UNECE R156 STYLE</text>
{''.join(parts)}
<text x="500" y="520" fill="#F59E0B" font-family="monospace" font-size="14" text-anchor="middle">VERSION MUST STRICTLY INCREASE - ROLLBACK BLOCKED</text>
</svg>"""
    out.write_text(svg, encoding="utf-8")
    return str(out)


def cli_main(argv=None):
    p = argparse.ArgumentParser(description="PHANTOM GRID :: pg-firmware")
    sp = p.add_subparsers(dest="cmd")
    s = sp.add_parser("sign"); s.add_argument("image"); s.add_argument("--seed-hex", required=True)
    s.add_argument("--version", type=int, required=True); s.add_argument("--out", default=None)
    v = sp.add_parser("verify"); v.add_argument("image"); v.add_argument("manifest")
    v.add_argument("--root-hex", required=True); v.add_argument("--counter", type=int, default=0)
    d = sp.add_parser("delta"); d.add_argument("old"); d.add_argument("new"); d.add_argument("--out", required=True)
    sp.add_parser("info")
    a = p.parse_args(argv)
    if a.cmd in (None, "info"):
        print("PHANTOM GRID :: SECURE BOOT & OTA SIGNER (pg-firmware)")
        print("HSM 根密鑰安全啟動與車載 OTA 差分簽名器 (17th Sovereign Weapon)")
    elif a.cmd == "sign":
        m = sign_firmware(bytes.fromhex(a.seed_hex), Path(a.image).read_bytes(), a.version)
        Path(a.out or a.image + ".manifest.json").write_text(json.dumps(m, indent=2))
        print("[SIGN] ok v%d" % a.version)
    elif a.cmd == "verify":
        ok, why = SecureBootVerifier(bytes.fromhex(a.root_hex), a.counter).verify(
            Path(a.image).read_bytes(), json.loads(Path(a.manifest).read_text()))
        print("[VERIFY]", "PASS" if ok else "FAIL", why)
        raise SystemExit(0 if ok else 2)
    elif a.cmd == "delta":
        o, n = Path(a.old).read_bytes(), Path(a.new).read_bytes()
        dl = make_delta(o, n); Path(a.out).write_bytes(dl)
        print(f"[DELTA] new={len(n)}B patch={len(dl)}B ratio={len(dl) / max(1, len(n)):.2%}")


if __name__ == "__main__":
    cli_main()
