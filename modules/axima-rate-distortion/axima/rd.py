"""率失真理论界与经验曲线 / Rate-distortion bounds and empirical curves.

纯标准库。区分两件事，绝不混为一谈：
1. 香农率失真下界（理论性质）：hamming_rd_lower_bound 给出均匀独立字母表在 Hamming 失真下
   任何编码都不可突破的最低码率，并可对小块码簿穷举验证。
2. 经验曲线（实测性质）：rate_distortion_curve 用 zlib 实测压缩字节与信息单元丢失率作图，
   属于经验测量，不当作香农下界本身。
"""

from __future__ import annotations

import itertools
import math
import zlib
from typing import Any, Callable, Dict, List, Optional, Sequence


def h2(p: float) -> float:
    """二元熵 H_2(p)（比特）。p 超出 [0, 1] 抛 ValueError。"""
    if p < 0.0 or p > 1.0:
        raise ValueError("p must be in [0, 1]")
    if p == 0.0 or p == 1.0:
        return 0.0
    return -p * math.log2(p) - (1.0 - p) * math.log2(1.0 - p)


def h2_inv(y: float) -> float:
    """二元熵在 [0, 0.5] 上的反函数，y ∈ [0, 1]，二分法收敛到 < 1e-12。"""
    if y < 0.0 or y > 1.0:
        raise ValueError("y must be in [0, 1]")
    lo, hi = 0.0, 0.5
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if h2(mid) < y:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def hamming_rd_lower_bound(alphabet_size: int, distortion: float) -> float:
    """均匀信源 Hamming 失真的香农率失真下界 R(D) ≥ log2 K - h2(D) - D*log2(K-1)。

    alphabet_size K >= 2；distortion D ∈ [0, 1]（平均每符号错比例）。
    返回单位为 bits/symbol，非负。
    """
    if alphabet_size < 2:
        raise ValueError("alphabet_size must be >= 2")
    if distortion < 0.0 or distortion > 1.0:
        raise ValueError("distortion must be in [0, 1]")
    if alphabet_size == 2:
        return max(0.0, 1.0 - h2(distortion))
    bound = (
        math.log2(alphabet_size)
        - h2(distortion)
        - distortion * math.log2(alphabet_size - 1)
    )
    return max(0.0, bound)


def rate_for_distortion(alphabet_size: int, max_distortion: float) -> float:
    """给定失真上限 D，由香农下界给出的必要最低码率（bits/symbol）。

    由于下界关于 D 单调不增，满足 D <= max_distortion 的任何码其码率都不低于此值。
    """
    return hamming_rd_lower_bound(alphabet_size, max_distortion)


def _min_block_distortion(source_word: Sequence[int], codewords: Sequence[Sequence[int]]) -> int:
    best = None
    for cw in codewords:
        d = sum(1 for a, b in zip(source_word, cw) if a != b)
        if best is None or d < best:
            best = d
    return best if best is not None else 0


def verify_codebook_bound(
    alphabet_size: int,
    source_dim: int,
    num_codewords: int,
    limit: int = 5000,
) -> Dict[str, Any]:
    """对小块码簿穷举验证香农率失真下界。

    枚举从 K^n 个源词中选出 m 个不同码字组成的全部 m-元码簿（受 limit 上限截断并如实报告是否截断），
    每个源词映射到最近码字（汉明距离），计算该码簿的平均失真与码率 log2(m)/n，
    检查每个码簿都满足 rate + 1e-9 >= R_lower(D)。
    """
    if alphabet_size < 2 or source_dim < 1:
        raise ValueError("invalid alphabet_size or source_dim")
    total_words = alphabet_size ** source_dim
    if num_codewords < 1 or num_codewords > total_words:
        raise ValueError("num_codewords out of range")

    words = list(itertools.product(range(alphabet_size), repeat=source_dim))
    total_codebooks = math.comb(total_words, num_codewords)
    rate_bits = math.log2(num_codewords) / source_dim

    checked = 0
    violations = 0
    max_distortion_seen = 0.0
    min_slack = None  # type: Optional[float]
    for cw_tuple in itertools.islice(itertools.combinations(words, num_codewords), limit):
        cw_list = list(cw_tuple)
        total_hamming = sum(_min_block_distortion(w, cw_list) for w in words)
        d_rate = total_hamming / (total_words * source_dim)
        bound = hamming_rd_lower_bound(alphabet_size, d_rate)
        slack = rate_bits - bound
        if min_slack is None or slack < min_slack:
            min_slack = slack
        if slack < -1e-9:
            violations += 1
        if d_rate > max_distortion_seen:
            max_distortion_seen = d_rate
        checked += 1

    return {
        "alphabet_size": alphabet_size,
        "source_dim": source_dim,
        "num_codewords": num_codewords,
        "rate_bits_per_symbol": round(rate_bits, 6),
        "total_codebooks": total_codebooks,
        "checked": checked,
        "truncated": checked < total_codebooks,
        "violations": violations,
        "max_distortion_seen": round(max_distortion_seen, 6),
        "min_slack": round(min_slack, 6) if min_slack is not None else None,
        "verified": violations == 0,
    }


def empirical_distortion(source_units: Sequence[str], kept_units: Sequence[str]) -> float:
    """信息单元丢失率：源中未原样保留的非空单元比例（0 表示全保留）。"""
    src = [u for u in source_units if u.strip()]
    if not src:
        return 0.0
    kept = set(kept_units)
    missing = sum(1 for u in src if u not in kept)
    return missing / len(src)


def rate_distortion_curve(
    units: Sequence[str],
    budgets: Sequence[int],
    selector: Optional[Callable[[Sequence[str], int], List[str]]] = None,
) -> List[Dict[str, Any]]:
    """经验率失真曲线：真实 zlib 压缩码率（bits/unit）与单元丢失率。

    这是经验测量曲线，不是香农下界；嵌套式前预算选择保证失真随 budget 单调不增。
    """
    clean = [u for u in units if u.strip()]
    n = len(clean)

    def default_select(seq: Sequence[str], b: int) -> List[str]:
        return list(seq[:max(0, b)])

    choose = selector or default_select
    points: List[Dict[str, Any]] = []
    for b in budgets:
        kept = choose(clean, int(b))
        payload = "\n".join(kept).encode("utf-8")
        rate_bytes = len(zlib.compress(payload, 9))
        rate_bits_per_unit = (rate_bytes * 8.0 / n) if n else 0.0
        points.append({
            "budget": int(b),
            "kept_units": len(kept),
            "encoded_bytes": rate_bytes,
            "rate_bits_per_unit": round(rate_bits_per_unit, 4),
            "distortion": round(empirical_distortion(clean, kept), 6),
        })
    return points
