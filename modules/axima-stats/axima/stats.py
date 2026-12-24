"""统计与概率基础 / Statistics & probability basics.

描述统计、分位数、正态分布密度、确定性洗牌、蒙特卡洛。纯标准库，
随机数可注入 seed 保证可复现。
Descriptive stats, percentiles, normal PDF, seeded shuffle, Monte Carlo.
Standard library only, reproducible via injectable RNG/seed.

标准库实现，零重依赖 / Standard library only, no heavy deps.
"""

from __future__ import annotations

import math
import random
from typing import List, Optional, Sequence


def mean(xs: Sequence[float]) -> float:
    if not xs:
        raise ValueError("empty data")
    return sum(xs) / len(xs)


def variance(xs: Sequence[float], sample: bool = False) -> float:
    if len(xs) < (2 if sample else 1):
        raise ValueError("not enough data")
    m = mean(xs)
    denom = len(xs) - 1 if sample else len(xs)
    return sum((x - m) ** 2 for x in xs) / denom


def stddev(xs: Sequence[float], sample: bool = False) -> float:
    return math.sqrt(variance(xs, sample))


def percentile(xs: Sequence[float], p: float) -> float:
    """线性插值分位数，p in [0, 100] / Linear-interpolated percentile."""
    if not xs or not (0 <= p <= 100):
        raise ValueError("bad data or percentile")
    s = sorted(xs)
    k = (len(s) - 1) * p / 100.0
    lo = math.floor(k)
    hi = math.ceil(k)
    if lo == hi:
        return float(s[int(k)])
    return s[lo] + (s[hi] - s[lo]) * (k - lo)


def normal_pdf(x: float, mu: float = 0.0, sigma: float = 1.0) -> float:
    if sigma <= 0:
        raise ValueError("sigma > 0")
    return math.exp(-0.5 * ((x - mu) / sigma) ** 2) / (sigma * math.sqrt(2 * math.pi))


def shuffle(xs: Sequence, seed: Optional[int] = None) -> List:
    """确定性洗牌（不修改输入）/ Deterministic shuffle (non-mutating)."""
    out = list(xs)
    random.Random(seed).shuffle(out)
    return out


def montecarlo_pi(n: int = 10000, seed: Optional[int] = None) -> float:
    """蒙特卡洛估计 π / Monte Carlo estimate of pi."""
    if n < 1:
        raise ValueError("n >= 1")
    rng = random.Random(seed)
    inside = sum(1 for _ in range(n) if rng.random() ** 2 + rng.random() ** 2 <= 1.0)
    return 4.0 * inside / n
