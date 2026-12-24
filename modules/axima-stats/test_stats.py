"""axima-stats 算法测试."""
from __future__ import annotations
import os, sys, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stats import mean, variance, stddev, percentile, normal_pdf, shuffle, montecarlo_pi


def test_mean_var():
    xs = [2, 4, 4, 4, 5, 5, 7, 9]
    assert mean(xs) == 5.0
    assert abs(variance(xs) - 4.0) < 1e-9
    assert abs(stddev(xs) - 2.0) < 1e-9


def test_percentile():
    xs = [1, 2, 3, 4, 5]
    assert percentile(xs, 50) == 3.0
    assert percentile(xs, 0) == 1.0
    assert percentile(xs, 100) == 5.0


def test_normal_pdf():
    assert abs(normal_pdf(0) - 0.3989423) < 1e-6
    assert normal_pdf(0) > normal_pdf(1)


def test_shuffle_deterministic():
    xs = [1, 2, 3, 4, 5]
    a, b = shuffle(xs, seed=42), shuffle(xs, seed=42)
    assert a == b and sorted(a) == xs and xs == [1, 2, 3, 4, 5]


def test_montecarlo_pi():
    est = montecarlo_pi(20000, seed=1)
    assert abs(est - 3.14159) < 0.05


def main():
    tests = [test_mean_var, test_percentile, test_normal_pdf, test_shuffle_deterministic, test_montecarlo_pi]
    fails = 0
    for fn in tests:
        try: fn(); print(f"[PASS] {fn.__name__}")
        except Exception: fails += 1; print(f"[FAIL] {fn.__name__}"); traceback.print_exc()
    if fails: print(f"[FAIL] axima-stats: {fails} failed"); return 1
    print("[PASS] axima-stats all tests passed")
    return 0


if __name__ == "__main__": raise SystemExit(main())
