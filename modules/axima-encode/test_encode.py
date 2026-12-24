"""axima-encode 算法测试."""
from __future__ import annotations
import os, sys, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from encode import (varint_encode, varint_decode, base32_encode, base32_decode,
                    rle_encode, rle_decode, bit_pack, bit_unpack)


def test_varint():
    for n in [0, 1, 127, 128, 300, 16384, 10**9]:
        raw = varint_encode(n)
        assert varint_decode(raw) == (n, len(raw))


def test_base32():
    for data in [b"", b"a", b"hello", bytes(range(32))]:
        assert base32_decode(base32_encode(data)) == data


def test_rle():
    runs = rle_encode(b"aaabbbbc")
    assert runs == [(97, 3), (98, 4), (99, 1)]
    assert rle_decode(runs) == b"aaabbbbc"


def test_bit_pack():
    vals = [1, 2, 3, 7, 0, 5]
    raw = bit_pack(vals, 3)
    assert bit_unpack(raw, 3, len(vals)) == vals


def test_varint_negative():
    try: varint_encode(-1); raise AssertionError("expected ValueError")
    except ValueError: pass


def main():
    tests = [test_varint, test_base32, test_rle, test_bit_pack, test_varint_negative]
    fails = 0
    for fn in tests:
        try: fn(); print(f"[PASS] {fn.__name__}")
        except Exception: fails += 1; print(f"[FAIL] {fn.__name__}"); traceback.print_exc()
    if fails: print(f"[FAIL] axima-encode: {fails} failed"); return 1
    print("[PASS] axima-encode all tests passed")
    return 0


if __name__ == "__main__": raise SystemExit(main())
