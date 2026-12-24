"""统一测试入口 / Unified test entry point.

运行全部测试，全部通过则打印 ``[PASS] axima-reversible all tests passed``。

语料为真实 Axima 文本（sample.txt），数字实时打印。纯标准库。
"""

from __future__ import annotations

import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from reversible import Packed, compression_ratio, decode, encode, tokenize, verify_roundtrip

SAMPLE = os.path.join(HERE, "sample.txt")


def _load() -> str:
    with open(SAMPLE, "r", encoding="utf-8") as handle:
        return handle.read()


def test_real_corpus_lossless() -> None:
    """真实语料：100% 无损 / Real corpus: 100% lossless."""
    text = _load()
    packed = encode(text)
    assert decode(packed) == text
    assert verify_roundtrip(text)
    print(f"    [INFO] {packed.original_chars} chars -> {packed.encoded_bytes} bytes, ratio={packed.ratio:.3f}")


def test_repeated_text_compresses() -> None:
    """重复文本真实压缩（ratio < 1）/ Repeated text actually compresses."""
    base = "Axima 可验证上下文压缩引擎，零模型零成本。"
    repeated = base * 20
    packed = encode(repeated)
    assert packed.ratio < 1.0
    assert verify_roundtrip(repeated)
    print(f"    [INFO] repeated x20: ratio={packed.ratio:.3f}")


def test_unicode_and_whitespace_preserved() -> None:
    """Unicode 与空白逐字保留 / Unicode and whitespace preserved exactly."""
    text = "Hello  world!\t中文\n\n  test  "
    assert verify_roundtrip(text)


def test_empty_text() -> None:
    assert verify_roundtrip("")
    assert encode("").original_tokens == 0


def test_dictionary_frequency_order() -> None:
    """高频 token 拿小 id / Frequent tokens get small ids."""
    # 高频 token 的 id 更小（index 更小）
    packed = encode("a a a b b b c")
    d = packed.dictionary
    assert d.index("a") < d.index("b") < d.index("c")


def test_deterministic() -> None:
    text = _load()
    assert encode(text).to_dict() == encode(text).to_dict()


def test_reverse_tampered_delta() -> None:
    """反向验证：篡改 delta 还原失败 / Tampered delta breaks round-trip."""
    text = _load()
    packed = encode(text)
    forged = Packed(packed.dictionary, [packed.deltas[0] + 1] + packed.deltas[1:], packed.original_chars, packed.original_tokens)
    try:
        result = decode(forged)
        assert result != text
    except IndexError:
        pass  # 篡改导致越界，也是「无法还原」的一种


def test_reverse_tampered_dictionary() -> None:
    """反向验证：篡改字典还原失败 / Tampered dictionary breaks round-trip."""
    text = _load()
    packed = encode(text)
    forged_dict = list(packed.dictionary)
    forged_dict[0] = forged_dict[0] + "篡改"
    forged = Packed(forged_dict, packed.deltas, packed.original_chars, packed.original_tokens)
    assert decode(forged) != text


def test_verify_roundtrip_on_any_text() -> None:
    """verify_roundtrip 对任意文本都验证自身无损 / Verifies any text's own losslessness."""
    # verify_roundtrip 的语义是「encode/decode 对输入文本无损」，不是「比对两文本」
    assert verify_roundtrip(_load())
    assert verify_roundtrip(_load() + "额外内容")
    assert verify_roundtrip("another arbitrary text 123!")


def main() -> int:
    tests = [
        test_real_corpus_lossless,
        test_repeated_text_compresses,
        test_unicode_and_whitespace_preserved,
        test_empty_text,
        test_dictionary_frequency_order,
        test_deterministic,
        test_reverse_tampered_delta,
        test_reverse_tampered_dictionary,
        test_verify_roundtrip_on_any_text,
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
        print(f"[FAIL] axima-reversible: {failures} failed")
        return 1
    print("[PASS] axima-reversible all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
