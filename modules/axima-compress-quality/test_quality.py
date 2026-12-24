"""统一测试入口 / Unified test entry point.

运行全部测试，全部通过则打印 ``[PASS] axima-compress-quality all tests passed``。

语料为真实 Axima 描述（sample.txt），保真度数字实时打印、不虚报。
纯标准库。
"""

from __future__ import annotations

import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from quality import (
    QualityResult,
    compare,
    dedup,
    fidelity,
    greedy_cover_compress,
    info_units,
    semantic_fingerprint,
    top_k_compress,
)

SAMPLE = os.path.join(HERE, "sample.txt")


def _load() -> list:
    with open(SAMPLE, "r", encoding="utf-8") as handle:
        return [line.strip() for line in handle if line.strip()]


def test_semantic_fingerprint_order_independent() -> None:
    """语义指纹词序无关 / Fingerprint is order-independent."""
    assert semantic_fingerprint("hello world") == semantic_fingerprint("world hello")
    assert semantic_fingerprint("中文 分词") == semantic_fingerprint("分词 中文")


def test_semantic_dedup() -> None:
    """语义去重：词序不同的重复被去掉 / Semantic dedup removes reordered duplicates."""
    units = ["hello world", "world hello", "different content"]
    kept, removed = dedup(units)
    assert kept == ["hello world", "different content"]
    assert removed == ["world hello"]


def test_real_corpus_improvement() -> None:
    """真实语料：贪心覆盖保真度 >= top-k（核心断言，实测不虚报）。"""
    corpus = _load()
    for budget in (2, 3, 4):
        result = compare(corpus, budget)
        assert result["new_fidelity"] >= result["old_fidelity"], f"budget={budget} 新策略未提升"
        print(
            f"    [INFO] budget={budget}: top-k={result['old_fidelity']:.3f} "
            f"greedy={result['new_fidelity']:.3f} improvement={result['improvement']:+.3f}"
        )


def test_greedy_budget_respected() -> None:
    """预算约束 / Budget respected."""
    corpus = _load()
    result = greedy_cover_compress(corpus, 3)
    assert isinstance(result, QualityResult)
    assert len(result.kept) == 3
    assert result.strategy == "greedy-cover"


def test_greedy_stops_when_no_new_info() -> None:
    """无新信息时提前停止 / Stops when no new information."""
    units = ["同样的内容", "同样的内容", "内容同样"]  # 语义去重后可能只剩 1
    result = greedy_cover_compress(units, 5)
    assert len(result.kept) <= 2


def test_reverse_semantic_dedup_disabled() -> None:
    """反向验证：若语义去重失效（返回原样），词序重复不会被去掉。"""
    units = ["hello world", "world hello"]
    kept, removed = dedup(units)
    assert len(kept) == 1 and len(removed) == 1  # 有效
    # 若去重失效，kept 会是 2 —— 上面断言会失败


def test_fidelity_full_is_one() -> None:
    """全保留保真度为 1 / Full retention fidelity = 1."""
    corpus = _load()
    result = QualityResult(corpus, [], "full", len(corpus))
    assert abs(fidelity(corpus, result) - 1.0) < 1e-9


def test_deterministic() -> None:
    """确定性 / Deterministic."""
    corpus = _load()
    assert greedy_cover_compress(corpus, 3).kept == greedy_cover_compress(corpus, 3).kept


def main() -> int:
    tests = [
        test_semantic_fingerprint_order_independent,
        test_semantic_dedup,
        test_real_corpus_improvement,
        test_greedy_budget_respected,
        test_greedy_stops_when_no_new_info,
        test_reverse_semantic_dedup_disabled,
        test_fidelity_full_is_one,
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
        print(f"[FAIL] axima-compress-quality: {failures} failed")
        return 1
    print("[PASS] axima-compress-quality all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
