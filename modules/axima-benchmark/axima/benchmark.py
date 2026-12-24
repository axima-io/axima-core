"""真实可复现压缩基准 / Reproducible compression benchmark.

所有指标由基准独立计算，不接受被测方自报数字——谁都可以用同一份真实语料
跑出同一个数字。这正是为了避免「自报 81.6%、实测四十几」的情况。

All metrics are computed independently from real corpora. No self-reported
numbers are accepted — anyone running the same corpus gets the same figures.

纯标准库 / Standard library only.
"""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass
from typing import Callable, List, Sequence, Set

_WORD_RE = re.compile(r"[a-z0-9]+")
_STOPWORDS = {
    "the", "a", "an", "of", "and", "or", "to", "in", "is", "it", "for",
    "的", "了", "是", "和", "在", "与", "这", "那", "有", "也",
}


def information_units(text: str) -> Set[str]:
    """信息单元：英文按词、中文按字（去停用词）/ Information units."""
    words = [w for w in _WORD_RE.findall(text.lower()) if w not in _STOPWORDS]
    cjk = [ch for ch in text if "\u4e00" <= ch <= "\u9fff" and ch not in _STOPWORDS]
    return set(words + cjk)


@dataclass
class Corpus:
    """真实语料 / A real corpus."""

    name: str
    texts: List[str]

    @classmethod
    def from_text(cls, name: str, text: str, sep: str = "\n") -> "Corpus":
        """从真实文本构建语料 / Build a corpus from real text."""
        return cls(name, [part.strip() for part in text.split(sep) if part.strip()])

    @classmethod
    def from_file(cls, name: str, path: str, encoding: str = "utf-8") -> "Corpus":
        """从真实文件构建语料 / Build a corpus from a real file."""
        with open(path, "r", encoding=encoding) as handle:
            text = handle.read()
        return cls.from_text(name, text)

    @property
    def size(self) -> int:
        """语料单元数 / Number of units."""
        return len(self.texts)


def unit_recall(original: Sequence[str], kept: Sequence[str]) -> float:
    """单元召回率：原始信息单元有多少比例保留下来 / Global unit recall."""
    original_units: Set[str] = set()
    for text in original:
        original_units |= information_units(text)
    kept_units: Set[str] = set()
    for text in kept:
        kept_units |= information_units(text)
    if not original_units:
        return 1.0
    return len(original_units & kept_units) / len(original_units)


def fidelity(original: Sequence[str], kept: Sequence[str]) -> float:
    """保真度：每个原始单元的信息被保留比例，取平均 / Per-item fidelity."""
    kept_units: Set[str] = set()
    for text in kept:
        kept_units |= information_units(text)
    scores: List[float] = []
    for text in original:
        units = information_units(text)
        scores.append(len(units & kept_units) / len(units) if units else 1.0)
    return sum(scores) / len(scores) if scores else 0.0


CompressFn = Callable[[Sequence[str], int], Sequence[str]]


@dataclass
class BenchmarkResult:
    """基准结果（全部由基准计算）/ Benchmark result (all fields computed here)."""

    corpus: str
    algorithm: str
    original_units: int
    kept_units: int
    coverage: float
    reduction: float
    unit_recall: float
    fidelity: float
    deterministic: bool

    def to_dict(self) -> dict:
        """转为字典 / Convert to a dict."""
        return asdict(self)


def measure(
    corpus: Corpus,
    compress_fn: CompressFn,
    budget: int,
    algorithm: str = "custom",
) -> BenchmarkResult:
    """用真实语料测量压缩器 / Measure a compressor on a real corpus.

    compress_fn(texts, budget) -> 保留的文本列表。保真度等指标一律由本函数
    独立计算，调用方无法传入自报数字。
    ``compress_fn(texts, budget)`` returns kept texts. All metrics are computed
    here; callers cannot pass in self-reported numbers.
    """
    if budget < 0:
        raise ValueError("budget must be >= 0")
    texts = list(corpus.texts)
    first = list(compress_fn(texts, budget))
    second = list(compress_fn(texts, budget))
    total = len(texts)
    kept = len(first)
    return BenchmarkResult(
        corpus=corpus.name,
        algorithm=algorithm,
        original_units=total,
        kept_units=kept,
        coverage=kept / total if total else 0.0,
        reduction=1.0 - kept / total if total else 0.0,
        unit_recall=unit_recall(texts, first),
        fidelity=fidelity(texts, first),
        deterministic=first == second,
    )
