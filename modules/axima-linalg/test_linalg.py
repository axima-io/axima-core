"""统一测试入口 / Unified test entry point.

运行全部测试，全部通过则打印 ``[PASS] axima-linalg all tests passed``。

真实数据 + 数学性质验证，纯标准库。
"""

from __future__ import annotations

import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from linalg import (
    add, cosine, dot, matmul, norm, scale,
    similarity_matrix, tfidf_vectors, transpose,
)


def _cjk(text):
    return [ch for ch in text if ch.strip()]


def test_dot_and_norm() -> None:
    assert dot([1, 2, 3], [4, 5, 6]) == 32
    assert norm([3, 4]) == 5.0
    print("    [INFO] dot=32 norm=5.0")


def test_cosine_properties() -> None:
    assert abs(cosine([1, 2, 3], [1, 2, 3]) - 1.0) < 1e-9
    assert abs(cosine([1, 0], [0, 1])) < 1e-9
    assert cosine([0, 0], [1, 1]) == 0.0  # 零向量
    assert abs(cosine([1, 0], [-1, 0]) + 1.0) < 1e-9


def test_vector_ops() -> None:
    assert add([1, 2], [3, 4]) == [4, 6]
    assert scale([1, 2, 3], 2) == [2, 4, 6]


def test_matrix_ops() -> None:
    assert matmul([[1, 2], [3, 4]], [[5, 6], [7, 8]]) == [[19, 22], [43, 50]]
    assert transpose([[1, 2, 3], [4, 5, 6]]) == [[1, 4], [2, 5], [3, 6]]


def test_dimension_mismatch() -> None:
    for fn in [lambda: dot([1, 2], [1]), lambda: add([1], [1, 2])]:
        try:
            fn()
            raise AssertionError("expected ValueError")
        except ValueError:
            pass


def test_tfidf_real_corpus() -> None:
    corpus = ["Axima 可验证压缩", "可验证压缩引擎", "完全不相关的内容"]
    vectors, vocab = tfidf_vectors(corpus, tokenizer=_cjk)
    assert len(vectors) == 3 and len(vocab) > 0
    sim = similarity_matrix(vectors)
    assert sim[0][1] > sim[0][2], "相似文档应比不相关文档更相似"
    print(f"    [INFO] tfidf sim(similar)={sim[0][1]:.3f} sim(unrelated)={sim[0][2]:.3f}")


def test_similarity_matrix_symmetric() -> None:
    vectors, _ = tfidf_vectors(["a b c", "a b d", "x y z"])
    sim = similarity_matrix(vectors)
    for i in range(len(sim)):
        for j in range(len(sim)):
            assert abs(sim[i][j] - sim[j][i]) < 1e-9


def test_empty() -> None:
    assert transpose([]) == []
    assert matmul([], []) == []
    vectors, vocab = tfidf_vectors([])
    assert vectors == [] and vocab == []


def test_deterministic() -> None:
    assert tfidf_vectors(["a b", "b c"]) == tfidf_vectors(["a b", "b c"])


def main() -> int:
    tests = [
        test_dot_and_norm,
        test_cosine_properties,
        test_vector_ops,
        test_matrix_ops,
        test_dimension_mismatch,
        test_tfidf_real_corpus,
        test_similarity_matrix_symmetric,
        test_empty,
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
        print(f"[FAIL] axima-linalg: {failures} failed")
        return 1
    print("[PASS] axima-linalg all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
