"""统一测试入口 / Unified test entry point.

运行全部测试，全部通过则打印 ``[PASS] axima-info all tests passed``。

真实语料 + 数学性质验证，纯标准库。
"""

from __future__ import annotations

import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from info import (
    compression_gain,
    conditional_entropy,
    cross_entropy,
    entropy,
    joint_entropy,
    kl_divergence,
    mutual_information,
    pmi,
    to_dict,
)

CORPUS = [('Axima', 'tech'), ('压缩', 'tech'), ('CJK', 'tech'), ('分词', 'nlp'),
          ('词频', 'nlp'), ('检索', 'nlp'), ('BM25', 'nlp'), ('压缩', 'nlp')]


def test_entropy_real_corpus() -> None:
    hx = entropy([p[0] for p in CORPUS])
    hy = entropy([p[1] for p in CORPUS])
    assert 0 < hx <= 3 and 0 < hy <= 1
    print(f"    [INFO] H(X)={hx:.4f} H(Y)={hy:.4f}")


def test_entropy_uniform_maximal() -> None:
    # 均匀分布熵 = log2(n)
    assert abs(entropy(['a', 'b', 'c', 'd']) - 2.0) < 1e-9
    assert entropy(['a', 'a', 'a']) == 0.0


def test_mutual_information_symmetric() -> None:
    ixy = mutual_information(CORPUS)
    iyx = mutual_information([(b, a) for a, b in CORPUS])
    assert abs(ixy - iyx) < 1e-9
    assert ixy >= 0


def test_mutual_information_independent() -> None:
    """独立变量互信息≈0 / Independent variables have ~0 MI."""
    pairs = [(x, y) for x in 'ab' for y in '12' for _ in range(100)]
    assert mutual_information(pairs) < 1e-6


def test_conditional_entropy_chain_rule() -> None:
    """链式法则 H(Y|X) = H(X,Y) - H(X) / Chain rule."""
    hyx = conditional_entropy(CORPUS)
    assert abs(hyx - (joint_entropy(CORPUS) - entropy([p[0] for p in CORPUS]))) < 1e-9
    assert hyx >= 0


def test_kl_nonnegative_and_zero() -> None:
    p = ['a'] * 8 + ['b'] * 2
    q = ['a'] * 5 + ['b'] * 5
    assert kl_divergence(p, q) > 0
    assert abs(kl_divergence(p, p)) < 1e-9


def test_cross_entropy_ge_entropy() -> None:
    """交叉熵 ≥ 熵 / Cross entropy >= entropy."""
    p = ['a'] * 8 + ['b'] * 2
    q = ['a'] * 5 + ['b'] * 5
    assert cross_entropy(p, q) >= entropy(p) - 1e-9


def test_pmi() -> None:
    assert pmi('压缩', 'tech', CORPUS) > 0
    assert pmi('压缩', '不存在', CORPUS) == float('-inf')


def test_compression_gain() -> None:
    original = ['a', 'b', 'c', 'd'] * 10
    compressed = ['a'] * 40  # 熵降到 0
    assert compression_gain(original, compressed) > 0


def test_to_dict() -> None:
    result = to_dict({'h': entropy(['a', 'b'])})
    assert result['h'] == 1.0


def test_empty() -> None:
    assert entropy([]) == 0.0
    assert mutual_information([]) == 0.0


def main() -> int:
    tests = [
        test_entropy_real_corpus,
        test_entropy_uniform_maximal,
        test_mutual_information_symmetric,
        test_mutual_information_independent,
        test_conditional_entropy_chain_rule,
        test_kl_nonnegative_and_zero,
        test_cross_entropy_ge_entropy,
        test_pmi,
        test_compression_gain,
        test_to_dict,
        test_empty,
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
        print(f"[FAIL] axima-info: {failures} failed")
        return 1
    print("[PASS] axima-info all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
