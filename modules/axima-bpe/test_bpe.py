"""统一测试入口 / Unified test entry point.

运行全部测试，全部通过则打印 ``[PASS] axima-bpe all tests passed``。

真实语料 + 无损验证，纯标准库。
"""

from __future__ import annotations

import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from bpe import BPETokenizer

CORPUS = [
    "Axima 可验证上下文压缩引擎",
    "Axima 可验证上下文压缩引擎",
    "评分竞争双通道去重撤销检测",
    "零模型零成本多轮不漂移",
    "CJK 分词与中文压缩优化",
    "BM25 词频检索可解释贡献",
    "Axima 可验证上下文压缩引擎",
]


def _tok() -> BPETokenizer:
    return BPETokenizer().learn(CORPUS, num_merges=30)


def test_learns_merges() -> None:
    tok = _tok()
    assert len(tok.merges) > 0
    assert tok.vocab_size > 0
    print(f"    [INFO] learned {len(tok.merges)} merges, vocab {tok.vocab_size}")


def test_roundtrip_real_corpus() -> None:
    tok = _tok()
    for text in CORPUS:
        assert tok.decode(tok.encode(text)) == text
    print(f"    [INFO] {len(CORPUS)} real sentences roundtrip OK")


def test_roundtrip_english() -> None:
    tok = BPETokenizer().learn(["low lower lowest", "low lower lowest", "newer wider"], 10)
    for w in ["low", "lower", "lowest", "newer", "unseen"]:
        assert tok.decode(tok.encode(w)) == w


def test_classic_merges() -> None:
    """经典 BPE 样例：low/er/est 应被学出。"""
    tok = BPETokenizer().learn(["low lower lowest"] * 5, 10)
    rules = [f"{a}{b}" for a, b in tok.merges]
    assert "lo" in rules
    assert tok.encode("lower") != list("lower")  # 有合并，不是纯字符


def test_token_count() -> None:
    tok = _tok()
    assert tok.token_count("Axima 可验证上下文压缩引擎") > 0
    assert tok.token_count("") == 0


def test_deterministic() -> None:
    t1 = BPETokenizer().learn(CORPUS, 20)
    t2 = BPETokenizer().learn(CORPUS, 20)
    assert t1.merge_rules == t2.merge_rules
    assert t1.encode("Axima 压缩") == t2.encode("Axima 压缩")


def test_invalid_merges() -> None:
    try:
        BPETokenizer().learn(CORPUS, -1)
        raise AssertionError("expected ValueError")
    except ValueError:
        pass


def test_empty_corpus() -> None:
    tok = BPETokenizer().learn([], 10)
    assert tok.merges == []
    assert tok.decode(tok.encode("hello")) == "hello"


def test_to_dict() -> None:
    data = _tok().to_dict()
    assert data["num_merges"] > 0
    assert isinstance(data["merge_rules"], list)


def main() -> int:
    tests = [
        test_learns_merges,
        test_roundtrip_real_corpus,
        test_roundtrip_english,
        test_classic_merges,
        test_token_count,
        test_deterministic,
        test_invalid_merges,
        test_empty_corpus,
        test_to_dict,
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
        print(f"[FAIL] axima-bpe: {failures} failed")
        return 1
    print("[PASS] axima-bpe all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
