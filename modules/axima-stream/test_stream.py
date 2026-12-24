"""统一测试入口 / Unified test entry point.

运行 axima-stream 全部测试，全部通过则打印
``[PASS] axima-stream all tests passed``。

语料为真实 Axima 描述（sample.txt），数字实时打印。纯标准库。
"""

from __future__ import annotations

import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from stream import Receipt, StreamCompressor, StreamState

SAMPLE = os.path.join(HERE, "sample.txt")


def _load() -> str:
    with open(SAMPLE, "r", encoding="utf-8") as handle:
        return handle.read()


def _feed_all(capacity=4, buffer_limit=2):
    compressor = StreamCompressor(capacity=capacity, buffer_limit=buffer_limit)
    receipts = []
    for line in _load().splitlines():
        if line.strip():
            receipts.append(compressor.feed(line))
    return compressor, receipts


def test_real_stream_incremental() -> None:
    """真实语料：增量处理，保留数受 capacity 限制 / Real stream: incremental."""
    compressor, receipts = _feed_all()
    assert len(receipts) == 8
    assert len(compressor.state.retained) <= 4
    assert all(isinstance(r, Receipt) for r in receipts)
    print(f"    [INFO] 8 feeds -> retained {len(compressor.state.retained)}, chain head {compressor.state.head[:12]}")


def test_chain_links() -> None:
    """凭证链前后相连 / Receipts chained."""
    _, receipts = _feed_all()
    for i in range(1, len(receipts)):
        assert receipts[i].previous == receipts[i - 1].chain_hash
    assert [r.step for r in receipts] == list(range(1, 9))


def test_verify_ok() -> None:
    """链验证通过 / Chain verifies."""
    compressor, _ = _feed_all()
    assert compressor.verify()
    assert isinstance(compressor.state, StreamState)


def test_tamper_history_detected() -> None:
    """反向验证：篡改历史凭证应断链 / Tampered history breaks chain."""
    compressor, _ = _feed_all()
    compressor.state.receipts[2].chain_hash = "0" * 64
    assert not compressor.verify()


def test_tamper_state_detected() -> None:
    """反向验证：篡改当前状态应验不过 / Tampered state fails."""
    compressor, _ = _feed_all()
    compressor.state.retained.append("伪造内容")
    assert not compressor.verify()


def test_buffer_not_compressed_until_limit() -> None:
    """缓冲未超限时不触发压缩 / No compression until buffer limit."""
    compressor = StreamCompressor(capacity=4, buffer_limit=3)
    compressor.feed("第一句")  # buffer=1
    compressor.feed("第二句")  # buffer=2
    assert len(compressor.state.buffer) == 2
    assert len(compressor.state.retained) == 0
    compressor.feed("第三句")  # buffer=3 → 触发
    assert len(compressor.state.buffer) == 0
    assert len(compressor.state.retained) <= 4


def test_invalid_config() -> None:
    for capacity, buffer_limit in [(0, 2), (2, 0)]:
        try:
            StreamCompressor(capacity=capacity, buffer_limit=buffer_limit)
            raise AssertionError("expected ValueError")
        except ValueError:
            pass


def test_deterministic() -> None:
    c1, _ = _feed_all()
    c2, _ = _feed_all()
    assert c1.state.retained == c2.state.retained
    assert c1.state.head == c2.state.head


def main() -> int:
    tests = [
        test_real_stream_incremental,
        test_chain_links,
        test_verify_ok,
        test_tamper_history_detected,
        test_tamper_state_detected,
        test_buffer_not_compressed_until_limit,
        test_invalid_config,
        test_deterministic,
    ]
    failures = 0
    for fn in tests:
        try:
            fn()
            print(f"[PASS] {fn.__name__}")
        except Exception:
            failures += 1
            print(f"[FAIL] {fn.__name__}")
            traceback.print_exc()
    if failures:
        print(f"[FAIL] axima-stream: {failures} failed")
        return 1
    print("[PASS] axima-stream all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
