"""ZDR 雙程物理銷毀：0xAA -> 0x00（針對可變 bytearray 原地覆寫）。"""


def zdr_destroy(buf: bytearray) -> int:
    """原地雙程覆寫，回傳殘留非零位元組數（應為 0）。"""
    if not isinstance(buf, bytearray):
        raise TypeError("zdr_destroy requires a bytearray")
    n = len(buf)
    buf[:] = b"\xAA" * n
    buf[:] = b"\x00" * n
    return sum(1 for b in buf if b != 0)
