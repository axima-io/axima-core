"""压缩保真度提升 / Fidelity-improving compression strategies.

Axima 现有压缩按「信息单元数」top-k 筛选，会重复保留重叠信息、丢掉只被
少数单元覆盖的信息。本模块用两种确定性改进：

1. 语义指纹去重：词序无关的指纹，"hello world" 与 "world hello" 视为同一内容；
2. 贪心最大覆盖：每步选能覆盖最多「尚未覆盖的原始信息」的单元，直到预算用完。

保真度用 benchmark 的同定义测量（每个原始单元的信息被保留内容覆盖的比例，
取平均），并真实对比旧/新策略——不虚报提升幅度。

Standard library only.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Dict, List, Sequence, Set

_WORD_RE = re.compile(r"[a-z0-9]+")
_STOPWORDS = {
    "the", "a", "an", "of", "and", "or", "to", "in", "is", "it", "for",
    "的", "了", "是", "和", "在", "与", "这", "那", "有", "也",
}


def info_units(text: str) -> Set[str]:
    """信息单元：英文按词、中文按字（去停用词）/ Information units."""
    words = [w for w in _WORD_RE.findall(text.lower()) if w not in _STOPWORDS]
    cjk = [ch for ch in text if "\u4e00" <= ch <= "\u9fff" and ch not in _STOPWORDS]
    return set(words + cjk)


def semantic_fingerprint(text: str) -> str:
    """语义指纹：排序后的信息单元，词序无关 / Order-independent fingerprint."""
    return "|".join(sorted(info_units(text)))


@dataclass
class QualityResult:
    """压缩结果 / Compression result."""

    kept: List[str]
    dropped: List[str]
    strategy: str
    budget: int
    dedup_removed: int = 0

    def to_dict(self) -> dict:
        """转为字典 / Convert to a dict."""
        return {
            "kept": list(self.kept),
            "dropped": list(self.dropped),
            "strategy": self.strategy,
            "budget": self.budget,
            "dedup_removed": self.dedup_removed,
            "coverage": self.coverage,
        }

    @property
    def coverage(self) -> float:
        """保留覆盖率 / Retention coverage."""
        total = len(self.kept) + len(self.dropped)
        return len(self.kept) / total if total else 0.0


def dedup(units: Sequence[str]) -> tuple:
    """语义去重：指纹相同只留首个 / Semantic dedup by order-independent fingerprint."""
    seen: Set[str] = set()
    kept: List[str] = []
    removed: List[str] = []
    for unit in units:
        fp = semantic_fingerprint(unit)
        if fp in seen:
            removed.append(unit)
            continue
        seen.add(fp)
        kept.append(unit)
    return kept, removed


def top_k_compress(units: Sequence[str], budget: int) -> QualityResult:
    """旧策略：按信息单元数 top-k / Old strategy: top-k by unit count."""
    deduped, removed = dedup(units)
    ranked = sorted(deduped, key=lambda u: (-len(info_units(u)), deduped.index(u)))
    kept = ranked[:budget]
    kept_set = set(kept)
    dropped = [u for u in deduped if u not in kept_set] + removed
    return QualityResult(kept, dropped, "top-k", budget, len(removed))


def greedy_cover_compress(units: Sequence[str], budget: int) -> QualityResult:
    """新策略：贪心最大覆盖 / New strategy: greedy maximum coverage.

    每步选能覆盖最多「尚未覆盖的原始信息单元」的单元，平局按原序。
    """
    if budget < 0:
        raise ValueError("budget must be >= 0")
    deduped, removed = dedup(units)
    covered: Set[str] = set()
    kept: List[str] = []

    while len(kept) < budget and deduped:
        best_idx = -1
        best_gain = -1
        for idx, unit in enumerate(deduped):
            gain = len(info_units(unit) - covered)
            if gain > best_gain:
                best_gain = gain
                best_idx = idx
        if best_gain <= 0:  # 无可新增信息，停止
            break
        chosen = deduped.pop(best_idx)
        kept.append(chosen)
        covered |= info_units(chosen)

    kept_set = set(kept)
    dropped = [u for u in deduped if u not in kept_set] + removed
    return QualityResult(kept, dropped, "greedy-cover", budget, len(removed))


def fidelity(original: Sequence[str], result: QualityResult) -> float:
    """保真度：与 benchmark 同定义 / Fidelity, same definition as benchmark."""
    kept_units: Set[str] = set()
    for text in result.kept:
        kept_units |= info_units(text)
    scores: List[float] = []
    for text in original:
        units = info_units(text)
        scores.append(len(units & kept_units) / len(units) if units else 1.0)
    return sum(scores) / len(scores) if scores else 0.0


def compare(original: Sequence[str], budget: int) -> dict:
    """真实对比旧/新策略，返回保真度数字（不夸大）/ Honest comparison."""
    old = top_k_compress(original, budget)
    new = greedy_cover_compress(original, budget)
    old_f = fidelity(original, old)
    new_f = fidelity(original, new)
    return {
        "budget": budget,
        "old_strategy": "top-k",
        "new_strategy": "greedy-cover",
        "old_fidelity": round(old_f, 6),
        "new_fidelity": round(new_f, 6),
        "improvement": round(new_f - old_f, 6),
        "old_kept": old.kept,
        "new_kept": new.kept,
    }
