"""统一测试入口 / Unified test entry point for axima-rate-distortion.

运行全部测试，全部通过则打印 ``[PASS] axima-rate-distortion all tests passed``。纯标准库。
"""

from __future__ import annotations

import math
import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from rd import (
    empirical_distortion,
    h2,
    h2_inv,
    hamming_rd_lower_bound,
    rate_distortion_curve,
    rate_for_distortion,
    verify_codebook_bound,
)

SAMPLE = os.path.join(HERE, "sample_corpus.txt")


def _sample() -> list:
    with open(SAMPLE, "r", encoding="utf-8") as handle:
        return [line.strip() for line in handle if line.strip()]


def test_binary_entropy_and_inverse() -> None:
    assert h2(0.0) == 0.0 and h2(1.0) == 0.0
    assert abs(h2(0.5) - 1.0) < 1e-12
    for y in (0.0, 0.1, 0.5, 0.9, 1.0):
        p = h2_inv(y)
        assert 0.0 <= p <= 0.5
        assert abs(h2(p) - y) < 1e-9, (y, p)


def test_binary_rd_bound_equals_classic_formula() -> None:
    # K=2 时公式 log2(2)-h2(D) = 1-h2(D)，与精确二元对称信道 RD 函数一致
    for r in (0.0, 0.2, 0.5, 0.8, 1.0):
        d = h2_inv(1.0 - r)
        assert abs(hamming_rd_lower_bound(2, d) - r) < 1e-9
        assert abs(rate_for_distortion(2, d) - r) < 1e-9
    # 码率超过 log2(2)=1 时失真可达 0，下界仍封顶于 1 bit/symbol
    assert abs(hamming_rd_lower_bound(2, 0.0) - 1.0) < 1e-12


def test_invalid_inputs_raise() -> None:
    for bad_call in (
        lambda: h2(-0.1),
        lambda: h2(1.2),
        lambda: h2_inv(1.5),
        lambda: hamming_rd_lower_bound(1, 0.2),
        lambda: hamming_rd_lower_bound(2, 1.5),
    ):
        try:
            bad_call()
        except ValueError:
            continue
        raise AssertionError("expected ValueError")


def test_exhaustive_codebooks_binary_and_ternary() -> None:
    # 穷举全部码簿，零违规：直接验证香农下界在固定长度块码上成立
    for (k, n, m) in [(2, 2, 2), (2, 3, 2), (2, 3, 3), (3, 2, 3), (3, 2, 4), (3, 2, 6)]:
        res = verify_codebook_bound(k, n, m)
        assert res["verified"] is True and res["violations"] == 0
        assert res["truncated"] is False
        assert res["checked"] == res["total_codebooks"]
        print(
            f"    [INFO] K={k} n={n} m={m}: checked={res['checked']} codebooks, "
            f"min_slack={res['min_slack']}, max_distortion={res['max_distortion_seen']}"
        )


def test_truncation_is_reported_honestly() -> None:
    res = verify_codebook_bound(2, 6, 4, limit=10)
    assert res["checked"] == 10 and res["total_codebooks"] == math.comb(64, 4)
    assert res["truncated"] is True


def test_empirical_distortion_bounds() -> None:
    assert empirical_distortion([], []) == 0.0
    src = ["a", "b", "c", " "]
    assert empirical_distortion(src, src[:3]) == 0.0  # 空白行不计入源单元
    assert abs(empirical_distortion(src[:3], ["a"]) - 2 / 3) < 1e-9


def test_empirical_curve_real_zlib_monotonic() -> None:
    lines = _sample()
    assert len(lines) >= 10
    budgets = [2, 4, 6, 8, len(lines)]
    curve = rate_distortion_curve(lines, budgets)
    distortions = [p["distortion"] for p in curve]
    assert distortions == sorted(distortions, reverse=True)
    assert curve[-1]["distortion"] == 0.0
    assert curve[-1]["encoded_bytes"] > 0
    for p in curve:
        print(
            f"    [INFO] budget={p['budget']}: rate={p['rate_bits_per_unit']} bits/unit, "
            f"distortion={p['distortion']}"
        )


def main() -> int:
    tests = [
        test_binary_entropy_and_inverse,
        test_binary_rd_bound_equals_classic_formula,
        test_invalid_inputs_raise,
        test_exhaustive_codebooks_binary_and_ternary,
        test_truncation_is_reported_honestly,
        test_empirical_distortion_bounds,
        test_empirical_curve_real_zlib_monotonic,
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
        print(f"[FAIL] axima-rate-distortion: {failures} failed")
        return 1
    print("[PASS] axima-rate-distortion all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
