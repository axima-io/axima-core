"""优化算法库 / Optimization algorithms.

纯标准库实现 AI 核心嘅「求解」层：梯度下降、模拟退火、遗传算法、贪心、
动态规划。全部用有解析解/已知最优解嘅真实问题验证，数字可复算、不虚报。

这系比单一数据结构更广嘅方向——优化系训练模型同组合决策嘅引擎。

Standard library optimization algorithms: gradient descent, simulated annealing,
genetic algorithm, greedy and dynamic programming. Verified against problems
with analytic/known optima. Deterministic and reproducible.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Callable, Dict, List, Sequence, Tuple

Point = List[float]


# ---------------- 梯度下降 ----------------

@dataclass
class GDResult:
    """梯度下降结果 / Gradient descent result."""
    point: Point
    value: float
    iterations: int
    converged: bool

    def to_dict(self) -> dict:
        return {"point": [round(x, 6) for x in self.point], "value": round(self.value, 6),
                "iterations": self.iterations, "converged": self.converged}


def gradient_descent(
    f: Callable[[Point], float],
    grad: Callable[[Point], Point],
    start: Point,
    lr: float = 0.1,
    max_iter: int = 1000,
    tol: float = 1e-9,
) -> GDResult:
    """梯度下降 / Gradient descent with convergence check."""
    if lr <= 0 or max_iter < 1:
        raise ValueError("invalid lr or max_iter")
    point = list(start)
    prev = f(point)
    for i in range(1, max_iter + 1):
        g = grad(point)
        point = [x - lr * gx for x, gx in zip(point, g)]
        current = f(point)
        if abs(prev - current) < tol:
            return GDResult(point, current, i, True)
        prev = current
    return GDResult(point, prev, max_iter, False)


def quadratic_f(point: Point) -> float:
    """测试函数 f(x) = (x-3)^2，解析最优 x=3, f=0 / Analytic optimum at x=3."""
    return sum((x - 3.0) ** 2 for x in point)


def quadratic_grad(point: Point) -> Point:
    return [2.0 * (x - 3.0) for x in point]


# ---------------- 模拟退火 ----------------

@dataclass
class SAResult:
    """模拟退火结果 / Simulated annealing result."""
    state: List[int]
    cost: float
    iterations: int

    def to_dict(self) -> dict:
        return {"state": list(self.state), "cost": round(self.cost, 6), "iterations": self.iterations}


def simulated_annealing(
    cost_fn: Callable[[List[int]], float],
    neighbor_fn: Callable[[List[int]], List[int]],
    start: List[int],
    iterations: int = 500,
    t0: float = 10.0,
    seed: int = 42,
) -> SAResult:
    """模拟退火 / Simulated annealing (deterministic with seed)."""
    rng = random.Random(seed)
    current = list(start)
    current_cost = cost_fn(current)
    best, best_cost = list(current), current_cost
    for i in range(1, iterations + 1):
        temp = t0 * (1.0 - i / iterations) + 1e-9
        candidate = neighbor_fn(current)
        candidate_cost = cost_fn(candidate)
        if candidate_cost < current_cost or rng.random() < math.exp((current_cost - candidate_cost) / temp):
            current, current_cost = candidate, candidate_cost
        if current_cost < best_cost:
            best, best_cost = list(current), current_cost
    return SAResult(best, best_cost, iterations)


# ---------------- 遗传算法 ----------------

@dataclass
class GAResult:
    """遗传算法结果 / Genetic algorithm result."""
    best: List[int]
    value: float
    generations: int

    def to_dict(self) -> dict:
        return {"best": list(self.best), "value": round(self.value, 6), "generations": self.generations}


def genetic_algorithm(
    value_fn: Callable[[List[int]], float],
    length: int,
    population_size: int = 20,
    generations: int = 50,
    seed: int = 42,
) -> GAResult:
    """遗传算法（最大化）/ Genetic algorithm (maximization), deterministic with seed."""
    rng = random.Random(seed)
    population = [[rng.randint(0, 1) for _ in range(length)] for _ in range(population_size)]
    best = max(population, key=value_fn)
    best_value = value_fn(best)
    for _ in range(generations):
        # 选择：按适应度比例（tournament 简化）
        scored = sorted(population, key=value_fn, reverse=True)
        parents = scored[: max(2, population_size // 2)]
        children: List[List[int]] = []
        while len(children) < population_size:
            p1, p2 = rng.sample(parents, 2)
            point = rng.randint(1, length - 1) if length > 1 else 0
            child = p1[:point] + p2[point:]
            if rng.random() < 0.1:  # 变异
                idx = rng.randrange(length)
                child[idx] ^= 1
            children.append(child)
        population = children
        gen_best = max(population, key=value_fn)
        if value_fn(gen_best) > best_value:
            best, best_value = gen_best, value_fn(gen_best)
    return GAResult(best, best_value, generations)


def ones_count(ind: List[int]) -> float:
    """测试函数：最大化 1 嘅个数，最优全 1 / Maximize count of ones (all-ones optimum)."""
    return float(sum(ind))


# ---------------- 贪心 + 动态规划 ----------------

def greedy_activity_selection(activities: Sequence[Tuple[float, float]]) -> List[int]:
    """贪心活动选择：按结束时间排序，选最多不冲突活动 / Activity selection by finish time."""
    if not activities:
        return []
    indexed = sorted(enumerate(activities), key=lambda x: x[1][1])  # 按结束时间
    selected = []
    last_finish = float("-inf")
    for idx, (start, finish) in indexed:
        if start >= last_finish:
            selected.append(idx)
            last_finish = finish
    return selected


def knapsack_01(values: Sequence[int], weights: Sequence[int], capacity: int) -> int:
    """0/1 背包动态规划，返回最大价值 / 0/1 knapsack (DP), returns max value."""
    n = len(values)
    if len(weights) != n or capacity < 0:
        raise ValueError("invalid input")
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        v, w = values[i - 1], weights[i - 1]
        for cap in range(capacity + 1):
            dp[i][cap] = dp[i - 1][cap]
            if w <= cap:
                dp[i][cap] = max(dp[i][cap], dp[i - 1][cap - w] + v)
    return dp[n][capacity]


def to_dict(result) -> dict:
    """序列化结果 / Serialize a result."""
    return result.to_dict()
