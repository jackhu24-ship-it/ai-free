# -*- coding: utf-8 -*-
import sys, subprocess, json, hashlib
from pathlib import Path
import pytest

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent.parent))
from tools.phantom_grid_firmware.phantom_grid_firmware import *

SEED1 = bytes.fromhex("9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60")
PUB1 = bytes.fromhex("d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a")
SIG1 = bytes.fromhex("e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e065224901555fb8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b")


def test_rfc8032_vector1_pubkey():
    assert ed25519_public(SEED1) == PUB1


def test_rfc8032_vector1_signature():
    assert ed25519_sign(SEED1, b"") == SIG1


def test_rfc8032_verify():
    assert ed25519_verify(PUB1, b"", SIG1)
    assert not ed25519_verify(PUB1, b"x", SIG1)


def test_sign_verify_roundtrip():
    img = b"FIRMWARE" * 100
    m = sign_firmware(SEED1, img, 5)
    ok, why = SecureBootVerifier(PUB1, 4).verify(img, m)
    assert ok and why == "OK"


def test_tampered_image_rejected():
    m = sign_firmware(SEED1, b"good", 2)
    ok, why = SecureBootVerifier(PUB1).verify(b"evil", m)
    assert not ok and why == "IMAGE_HASH_MISMATCH"


def test_untrusted_signer_rejected():
    other = bytes(range(32))
    m = sign_firmware(other, b"img", 2)
    ok, why = SecureBootVerifier(PUB1).verify(b"img", m)
    assert not ok and why == "UNTRUSTED_SIGNER"


def test_anti_rollback():
    v = SecureBootVerifier(PUB1)
    assert v.verify(b"a", sign_firmware(SEED1, b"a", 3))[0]
    ok, why = v.verify(b"b", sign_firmware(SEED1, b"b", 2))
    assert not ok and why.startswith("ROLLBACK_BLOCKED")
    assert not v.verify(b"a", sign_firmware(SEED1, b"a", 3))[0]  # replay same version


def test_delta_roundtrip_and_ratio():
    old = bytes((i * 7) % 251 for i in range(20000))
    new = old[:10000] + b"PATCHED-REGION!!" + old[10016:]
    dl = make_delta(old, new)
    assert apply_delta(old, dl) == new
    assert len(dl) < len(new) * 0.15


def test_delta_corruption_detected():
    old = b"abcdefghijklmnop" * 50
    new = old + b"tail"
    dl = bytearray(make_delta(old, new))
    dl[-1] ^= 1
    with pytest.raises(ValueError):
        apply_delta(old, bytes(dl))


def test_malformed_manifest():
    ok, why = SecureBootVerifier(PUB1).verify(b"x", {"nope": 1})
    assert not ok and why == "MALFORMED_MANIFEST"


def test_svg(tmp_path):
    assert "pg-firmware" in Path(generate_svg(str(tmp_path / "a.svg"))).read_text(encoding="utf-8")


def test_cli_info():
    r = subprocess.run([sys.executable, "-X", "utf8", str(D / "phantom_grid_firmware.py"), "info"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", check=True)
    assert "pg-firmware" in r.stdout
