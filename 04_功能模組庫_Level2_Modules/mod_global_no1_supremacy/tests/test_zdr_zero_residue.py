import os

import pytest
from zdr_destroyer import zdr_destroy


@pytest.mark.parametrize("n", [0, 1, 4096, 1024 * 1024])
def test_residue_zero(n):
    buf = bytearray(os.urandom(n))
    assert zdr_destroy(buf) == 0
    assert not any(buf)


def test_rejects_immutable():
    with pytest.raises(TypeError):
        zdr_destroy(b"secret")  # type: ignore[arg-type]
