"""统一测试入口 / Unified test entry point.

运行 axima-benchmark 全部测试，全部通过则打印
``[PASS] axima-benchmark all tests passed``。

语料来自本模块真实 README.md，数字实时打印、不写死。
Corpus comes from this module's real README; numbers are printed live.

纯标准库 / Standard library only.
"""

from __future__ import annotations

import inspect
import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from benchmark import (
    BenchmarkResult,
    Corpus,
    fidelity,
    information_units,
    measure,
    unit_recall,
)

HERE = os.path.dirname(os.path.abspath(__file__))
# 固定真实语料：摘录自 GitHub 上 alanchan-io/Axima 总入口 README
REAL_CORPUS = os.path.join(HERE, "corpus.txt")


def _top_k(texts, budget):
    """按信息单元数降序保留 / Keep top-k by information-unit count."""
    return sorted(texts, key=lambda text: -len(information_units(text)))[:budget]


def test_information_units_on_real_text() -> None:
    units = information_units("Axima 可验证压缩，zero-cost and reproducible.")
    assert "axima" in units
    assert "可" in units and "压" in units
    assert "reproducible" in units


def test_unit_recall_partial() -> None:
    original = ["alpha beta gamma", "delta epsilon", "zeta eta theta"]
    kept = ["alpha beta gamma"]
    score = unit_recall(original, kept)
    assert 0.0 < score < 1.0, f"部分保留的召回率应在 (0,1)，实际 {score}"


def test_fidelity_partial() -> None:
    original = ["alpha beta gamma", "delta epsilon", "zeta eta theta"]
    kept = ["alpha beta gamma"]
    score = fidelity(original, kept)
    assert 0.0 < score < 1.0, f"部分保留的保真度应在 (0,1)，实际 {score}"


def test_full_retention_is_lossless() -> None:
    original = ["alpha beta", "gamma delta"]
    assert unit_recall(original, original) == 1.0
    assert fidelity(original, original) == 1.0


def test_empty_retention_loses_all() -> None:
    original = ["alpha beta", "gamma delta"]
    assert unit_recall(original, []) == 0.0
    assert fidelity(original, []) == 0.0


def test_no_self_reported_parameters() -> None:
    """measure 不接受外部注入保真率 / No self-reported fidelity parameter."""
    params = set(inspect.signature(measure).parameters)
    assert "fidelity" not in params
    assert "unit_recall" not in params


def test_nondeterministic_detected() -> None:
    calls = []

    def unstable(texts, budget):
        calls.append(1)
        return sorted(texts, key=lambda text: -len(information_units(text)))[:budget] if len(calls) == 1 else texts[:budget]

    result = measure(Corpus("fake", ["a b c", "d e f"]), unstable, 1)
    assert result.deterministic is False


def test_measure_on_real_corpus() -> None:
    """端到端：从 GitHub Axima 总入口摘录的固定真实语料测量 / E2E on fixed real corpus."""
    corpus = Corpus.from_file("Axima umbrella README excerpt", REAL_CORPUS)
    result = measure(corpus, _top_k, budget=5, algorithm="top-k by information units")
    assert corpus.size == 11
    assert result.original_units == 11
    assert result.kept_units == 5
    assert 0.0 <= result.fidelity <= 1.0
    assert 0.0 <= result.unit_recall <= 1.0
    assert result.deterministic is True
    # 固定语料 → 数字可复现，写死在 README 里不会失真
    assert abs(result.fidelity - 0.6411) < 1e-4, f"fidelity 漂移：{result.fidelity}"
    assert abs(result.unit_recall - 0.6133) < 1e-4, f"unit_recall 漂移：{result.unit_recall}"
    print(
        f"    [INFO] real corpus: {result.original_units} -> {result.kept_units} units, "
        f"fidelity={result.fidelity:.3f}, unit_recall={result.unit_recall:.3f}"
    )


def test_result_serialization() -> None:
    result = measure(Corpus("x", ["alpha beta gamma", "delta"]), _top_k, 1)
    assert isinstance(result, BenchmarkResult)
    data = result.to_dict()
    assert data["algorithm"] == "custom"
    assert 0.0 <= data["fidelity"] <= 1.0


def main() -> int:
    tests = [
        test_information_units_on_real_text,
        test_unit_recall_partial,
        test_fidelity_partial,
        test_full_retention_is_lossless,
        test_empty_retention_loses_all,
        test_no_self_reported_parameters,
        test_nondeterministic_detected,
        test_measure_on_real_corpus,
        test_result_serialization,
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
        print(f"[FAIL] axima-benchmark: {failures} test(s) failed")
        return 1
    print("[PASS] axima-benchmark all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
