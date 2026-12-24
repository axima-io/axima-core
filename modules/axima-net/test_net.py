"""axima-net 算法测试 / Algorithm tests."""
from __future__ import annotations
import os, sys, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from net import Frame, FrameCodec, SlidingWindow, crc32, verify_frame


def test_crc32_and_frame():
    f = Frame(1, b"hello")
    assert verify_frame(f)
    assert f.checksum == crc32(b"hello")
    assert Frame(1, b"hello", 0).checksum == f.checksum


def test_frame_roundtrip():
    f = Frame(7, b"payload")
    raw = f.to_bytes()
    codec = FrameCodec()
    got = codec.feed(raw)
    assert len(got) == 1
    assert got[0].seq == 7 and got[0].payload == b"payload" and verify_frame(got[0])


def test_fragmented_stream():
    raw = Frame(1, b"aaa").to_bytes() + Frame(2, b"bbbb").to_bytes()
    codec = FrameCodec()
    got = []
    for i in range(0, len(raw), 3):
        got.extend(codec.feed(raw[i:i+3]))
    assert [f.seq for f in got] == [1, 2]
    assert codec.pending == 0


def test_corrupted_frame_detected():
    f = Frame(1, b"data")
    assert not verify_frame(Frame(1, b"data", f.checksum ^ 1))


def test_sliding_window():
    w = SlidingWindow(3)
    assert w.send(0, b"a") and w.send(1, b"b") and w.send(2, b"c")
    assert not w.send(3, b"d")  # 超窗
    w.ack(0); w.ack(1); w.ack(2)
    assert w.base == 3
    assert w.unacked() == []


def test_bad_magic():
    try:
        FrameCodec().feed(b"XX" + b"\x00" * 20)
        raise AssertionError("expected ValueError")
    except ValueError:
        pass


def main():
    tests = [test_crc32_and_frame, test_frame_roundtrip, test_fragmented_stream,
             test_corrupted_frame_detected, test_sliding_window, test_bad_magic]
    fails = 0
    for fn in tests:
        try:
            fn(); print(f"[PASS] {fn.__name__}")
        except Exception:
            fails += 1; print(f"[FAIL] {fn.__name__}"); traceback.print_exc()
    if fails:
        print(f"[FAIL] axima-net: {fails} failed"); return 1
    print("[PASS] axima-net all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
