# -*- coding: utf-8 -*-
"""Rule 26 Stage 2 chaos quenching: pg-firmware"""
import sys, random
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
from tools.phantom_grid_firmware.phantom_grid_firmware import *

SEED = bytes(range(32))
PUB = ed25519_public(SEED)


def test_chaos_signature_bitflips_all_rejected():
    msg = b"payload"
    sig = ed25519_sign(SEED, msg)
    bad = 0
    for pos in range(64):
        for bit in (0, 3, 7):
            s = bytearray(sig); s[pos] ^= 1 << bit
            if ed25519_verify(PUB, msg, bytes(s)):
                bad += 1
    assert bad == 0


def test_chaos_garbage_pubkey_and_sig_never_raise():
    rnd = random.Random(5)
    for _ in range(200):
        pk = bytes(rnd.getrandbits(8) for _ in range(rnd.choice([0, 31, 32, 33])))
        sg = bytes(rnd.getrandbits(8) for _ in range(rnd.choice([0, 63, 64, 65])))
        assert ed25519_verify(pk, b"m", sg) in (True, False)


def test_chaos_malleable_S_rejected():
    msg = b"m"
    sig = ed25519_sign(SEED, msg)
    S = int.from_bytes(sig[32:], "little")
    forged = sig[:32] + (S + 2 ** 252 + 27742317777372353535851937790883648493).to_bytes(32, "little")[:32]
    assert not ed25519_verify(PUB, msg, forged)


def test_chaos_version_boundaries():
    v = SecureBootVerifier(PUB, 0)
    assert v.verify(b"x", sign_firmware(SEED, b"x", 2 ** 32 - 1))[0]
    with pytest.raises(ValueError):
        sign_firmware(SEED, b"x", 2 ** 32)
    with pytest.raises(ValueError):
        sign_firmware(SEED, b"x", -1)


def test_chaos_manifest_version_forged_to_bypass_counter():
    m = sign_firmware(SEED, b"x", 1)
    m["version"] = 99  # signature covers version -> must fail
    ok, why = SecureBootVerifier(PUB, 5).verify(b"x", m)
    assert not ok and why == "BAD_SIGNATURE"


def test_chaos_manifest_types_fuzz():
    for junk in [None, [], {"pubkey": 1, "sig": 2, "version": "a", "sha256": 3}, {"pubkey": "zz"}]:
        try:
            ok, _ = SecureBootVerifier(PUB).verify(b"x", junk)
        except TypeError:
            pytest.fail("verifier crashed on non-dict manifest")
        assert not ok


def test_chaos_delta_random_roundtrip():
    rnd = random.Random(9)
    for _ in range(30):
        old = bytes(rnd.getrandbits(8) for _ in range(rnd.randint(0, 600)))
        new = bytearray(old)
        for _ in range(rnd.randint(0, 6)):
            if new:
                new[rnd.randrange(len(new))] = rnd.getrandbits(8)
        new += bytes(rnd.getrandbits(8) for _ in range(rnd.randint(0, 40)))
        assert apply_delta(old, make_delta(old, bytes(new))) == bytes(new)


def test_chaos_delta_empty_and_hostile():
    assert apply_delta(b"", make_delta(b"", b"")) == b""
    for junk in [b"", b"PGD1", b"XXXX" + b"\0" * 40, b"PGD1" + b"\0" * 32 + b"C\x00"]:
        with pytest.raises(ValueError):
            apply_delta(b"abc", junk)


def test_chaos_delta_copy_out_of_range():
    import struct, hashlib
    d = b"PGD1" + hashlib.sha256(b"").digest() + b"C" + struct.pack("<II", 10, 10)
    with pytest.raises(ValueError):
        apply_delta(b"short", d)
