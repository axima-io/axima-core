"""统一测试入口 / Unified test entry point.

运行 axima-cjk 全部测试，全部通过则打印
``[PASS] axima-cjk all tests passed``。

纯标准库（unittest 风格断言，零第三方依赖）。
Pure standard library (unittest-style assertions, zero third-party deps).

运行方式 / Run::

    py test_cjk.py
    python test_cjk.py
"""

from __future__ import annotations

import os
import sys
import traceback

# 确保同目录模块可直接导入 / Ensure sibling imports.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from cjk import (
    cjk_chunks,
    cjk_ratio,
    frequencies,
    is_cjk,
    ngrams,
    segment,
)


def test_is_cjk() -> None:
    assert is_cjk("中") is True
    assert is_cjk("A") is False
    assert is_cjk("，") is False
    assert is_cjk("") is False
    assert is_cjk("中文") is False  # 长度 >1


def test_cjk_ratio() -> None:
    assert abs(cjk_ratio("中文ab") - 0.5) < 1e-9  # 2 CJK / 4 chars
    assert cjk_ratio("abc") == 0.0
    assert cjk_ratio("") == 0.0


def test_segment_uses_dictionary() -> None:
    tokens = segment("中文分词很有用")
    # 词典含「中文分词」「中文」「分词」，最大匹配应取「中文分词」
    assert "中文分词" in tokens
    assert all(t for t in tokens)


def test_segment_custom_dictionary() -> None:
    tokens = segment("人工智能", dictionary=["人工", "智能"])
    assert tokens == ["人工", "智能"]


def test_segment_groups_latin() -> None:
    tokens = segment("hello world 中文")
    assert "hello" in tokens
    assert "中文" in tokens


def test_ngrams() -> None:
    assert ngrams("中文分词", 2) == ["中文", "文分", "分词"]
    assert ngrams("abc", 1) == ["a", "b", "c"]
    assert ngrams("abc", 0) == []


def test_ngrams_cjk_only() -> None:
    result = ngrams("中a文", 2, cjk_only=True)
    assert result == []  # 每个 2-gram 都含 'a'


def test_frequencies() -> None:
    freq = frequencies(["中", "文", "中"])
    assert freq == {"中": 2, "文": 1}


def test_cjk_chunks() -> None:
    assert cjk_chunks("中文分词", 2) == ["中文", "分词"]
    assert cjk_chunks("abc", 2) == ["ab", "c"]
    assert cjk_chunks("", 2) == []


def test_cjk_chunks_invalid_max() -> None:
    try:
        cjk_chunks("x", 0)
        raise AssertionError("expected ValueError")
    except ValueError:
        pass


def main() -> int:
    tests = [
        test_is_cjk,
        test_cjk_ratio,
        test_segment_uses_dictionary,
        test_segment_custom_dictionary,
        test_segment_groups_latin,
        test_ngrams,
        test_ngrams_cjk_only,
        test_frequencies,
        test_cjk_chunks,
        test_cjk_chunks_invalid_max,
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
        print(f"[FAIL] axima-cjk: {failures} test(s) failed")
        return 1
    print("[PASS] axima-cjk all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
