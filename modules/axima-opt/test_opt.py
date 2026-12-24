"""统一测试入口 / Unified test entry point.

运行全部测试，全部通过则打印 ``[PASS] axima-opt all tests passed``。

全部用有解析解/已知最优解嘅问题验证，数字真实可复算。纯标准库。
"""

from __future__ import annotations

import os
import random
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from opt import (
    genetic_algorithm, gradient_descent, greedy_activity_selection,
    knapsack_01, ones_count, quadratic_f, quadratic_grad, simulated_annealing,
)


def test_gradient_descent_analytic() -> None:
    """f=(x-3)^2 解析最优 x=3, f=0。"""
    result = gradient_descent(quadratic_f, quadratic_grad, [0.0], lr=0.1)
    assert abs(result.point[0] - 3.0) < 1e-3
    assert result.value < 1e-6
    assert result.converged
    print(f"    [INFO] GD x={result.point[0]:.4f} f={result.value:.6f}")


def test_gradient_descent_multidim() -> None:
    result = gradient_descent(quadratic_f, quadratic_grad, [0.0, 0.0, 0.0], lr=0.1)
    assert all(abs(x - 3.0) < 1e-3 for x in result.point)


def test_knapsack_known_optimum() -> None:
    """经典 0/1 背包，已知最优 220。"""
    value = knapsack_01([60, 100, 120], [10, 20, 30], 50)
    assert value == 220
    print(f"    [INFO] knapsack={value} (optimum 220)")


def test_knapsack_edge() -> None:
    assert knapsack_01([], [], 10) == 0
    assert knapsack_01([1], [5], 3) == 0  # 装不下


def test_greedy_activity_selection() -> None:
    """已知最优可选 4 个活动。"""
    acts = [(1, 2), (3, 4), (0, 6), (5, 7), (8, 9)]
    selected = greedy_activity_selection(acts)
    assert len(selected) == 4
    print(f"    [INFO] greedy selected {selected}")


def test_genetic_algorithm_optimum() -> None:
    """最大化 1 的个数，最优全 1。"""
    result = genetic_algorithm(ones_count, 10, population_size=20, generations=50)
    assert result.value == 10.0
    assert all(x == 1 for x in result.best)
    print(f"    [INFO] GA best={result.best} value={result.value}")


def test_genetic_algorithm_deterministic() -> None:
    r1 = genetic_algorithm(ones_count, 8, generations=30)
    r2 = genetic_algorithm(ones_count, 8, generations=30)
    assert r1.best == r2.best and r1.value == r2.value


def test_simulated_annealing_optimum() -> None:
    """最小化 sum((x-2)^2)，最优全 2、cost=0。"""
    rng = random.Random(7)
    def cost(s): return sum((x - 2) ** 2 for x in s)
    def neighbor(s):
        s = list(s)
        i = rng.randrange(len(s))
        s[i] = rng.randint(0, 4)
        return s
    result = simulated_annealing(cost, neighbor, [0, 0, 0, 0], iterations=500)
    assert result.cost == 0
    assert result.state == [2, 2, 2, 2]
    print(f"    [INFO] SA cost={result.cost} state={result.state}")


def test_simulated_annealing_deterministic() -> None:
    def cost(s): return sum((x - 2) ** 2 for x in s)
    def neighbor(s):
        r = random.Random(3)
        s = list(s)
        s[r.randrange(len(s))] = r.randint(0, 4)
        return s
    r1 = simulated_annealing(cost, neighbor, [0, 0], iterations=50)
    r2 = simulated_annealing(cost, neighbor, [0, 0], iterations=50)
    assert r1.cost == r2.cost and r1.state == r2.state


def test_reverse_invalid_gd() -> None:
    try:
        gradient_descent(quadratic_f, quadratic_grad, [0.0], lr=0)
        raise AssertionError("expected ValueError")
    except ValueError:
        pass


def test_reverse_invalid_knapsack() -> None:
    try:
        knapsack_01([1, 2], [1], 10)
        raise AssertionError("expected ValueError")
    except ValueError:
        pass


def main() -> int:
    tests = [
        test_gradient_descent_analytic,
        test_gradient_descent_multidim,
        test_knapsack_known_optimum,
        test_knapsack_edge,
        test_greedy_activity_selection,
        test_genetic_algorithm_optimum,
        test_genetic_algorithm_deterministic,
        test_simulated_annealing_optimum,
        test_simulated_annealing_deterministic,
        test_reverse_invalid_gd,
        test_reverse_invalid_knapsack,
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
        print(f"[FAIL] axima-opt: {failures} failed")
        return 1
    print("[PASS] axima-opt all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
