"""信息论基础 / Information theory primitives.

纯标准库实现压缩与评测嘅数学根基：熵、联合熵、条件熵、互信息、KL 散度、
交叉熵、PMI。确定性、可验证，全部基于频率分布（无需模型）。

Standard library only, deterministic, verifiable. The mathematical foundation
for compression and evaluation.
"""

from __future__ import annotations

import math
from collections import Counter
from typing import Dict, Iterable, List, Sequence, Tuple

_EPS = 1e-12


def _probs(counts: Counter) -> Dict[any, float]:
    total = sum(counts.values())
    if total == 0:
        return {}
    return {k: v / total for k, v in counts.items()}


def entropy(items: Sequence) -> float:
    """香农熵 H(X)，单位 bit / Shannon entropy in bits."""
    probs = _probs(Counter(items))
    return -sum(p * math.log2(p) for p in probs.values() if p > 0)


def joint_entropy(pairs: Sequence[Tuple]) -> float:
    """联合熵 H(X,Y) / Joint entropy."""
    return entropy(pairs)


def conditional_entropy(pairs: Sequence[Tuple]) -> float:
    """条件熵 H(Y|X) = H(X,Y) - H(X) / Conditional entropy."""
    xs = [p[0] for p in pairs]
    return joint_entropy(pairs) - entropy(xs)


def mutual_information(pairs: Sequence[Tuple]) -> float:
    """互信息 I(X;Y) = H(X) + H(Y) - H(X,Y) / Mutual information."""
    xs = [p[0] for p in pairs]
    ys = [p[1] for p in pairs]
    value = entropy(xs) + entropy(ys) - joint_entropy(pairs)
    return max(0.0, value)  # 理论上非负，数值误差钳制


def kl_divergence(p_items: Sequence, q_items: Sequence) -> float:
    """KL 散度 D_KL(P||Q)，基于两个样本估计嘅分布 / KL divergence."""
    p = _probs(Counter(p_items))
    q = _probs(Counter(q_items))
    if not p or not q:
        return 0.0
    # 只遍历 P 嘅支撑集；Q 中缺失元素用 eps 避免除零
    return sum(pi * math.log2(pi / q.get(k, _EPS)) for k, pi in p.items() if pi > 0)


def cross_entropy(p_items: Sequence, q_items: Sequence) -> float:
    """交叉熵 H(P,Q) / Cross entropy."""
    p = _probs(Counter(p_items))
    q = _probs(Counter(q_items))
    if not p or not q:
        return 0.0
    return -sum(pi * math.log2(q.get(k, _EPS)) for k, pi in p.items() if pi > 0)


def pmi(x: str, y: str, pairs: Sequence[Tuple], xy_counts: Counter | None = None) -> float:
    """点积互信息 PMI(x,y) = log2(P(x,y)/(P(x)P(y))) / Pointwise mutual information."""
    n = len(pairs)
    if n == 0:
        return 0.0
    if xy_counts is None:
        xy_counts = Counter(pairs)
    x_counts = Counter(p[0] for p in pairs)
    y_counts = Counter(p[1] for p in pairs)
    pxy = xy_counts.get((x, y), 0) / n
    px = x_counts.get(x, 0) / n
    py = y_counts.get(y, 0) / n
    if pxy <= 0 or px <= 0 or py <= 0:
        return float("-inf")
    return math.log2(pxy / (px * py))


def compression_gain(original: Sequence, compressed: Sequence) -> float:
    """压缩的信息增益：H(original) - H(compressed)（非负=减熵）。
    Information gain from compression (entropy reduction).
    """
    return entropy(original) - entropy(compressed)


def to_dict(values: Dict[str, float]) -> dict:
    """浮点值转可序列化（6 位）/ Serializable floats."""
    return {k: round(float(v), 6) for k, v in values.items()}
