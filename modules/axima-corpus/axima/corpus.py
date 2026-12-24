"""标准化评测语料集 / Standardized evaluation corpus.

固定、可复现的真实语料（按场景分组）+ 跨模块对比协议：所有压缩模块用
同一份语料、同一把尺评测，产出可比数字。零依赖——用 duck typing 调用
被测模块，不硬依赖任何 Axima 模块。

Fixed, reproducible real corpus (grouped by scenario) + a cross-module
comparison protocol: every compressor measured on the same data with the same
ruler, producing comparable numbers. Zero-dependency via duck typing.

Standard library only.
"""

from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Sequence, Set

_WORD_RE = re.compile(r"[a-z0-9]+")
_STOPWORDS = {"the", "a", "an", "of", "and", "or", "to", "in", "的", "了", "是", "和"}


def _units(text: str) -> Set[str]:
    words = [w for w in _WORD_RE.findall(text.lower()) if w not in _STOPWORDS]
    cjk = [ch for ch in text if "\u4e00" <= ch <= "\u9fff" and ch not in _STOPWORDS]
    return set(words + cjk)


def _sha256(text: str) -> str:
    import hashlib
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


@dataclass
class Case:
    """一个场景语料 / A scenario corpus."""

    name: str
    texts: List[str]

    @property
    def fingerprint(self) -> str:
        """语料指纹（顺序无关）/ Order-independent fingerprint."""
        return _sha256(json.dumps(sorted(self.texts), ensure_ascii=False, sort_keys=True))

    @property
    def size(self) -> int:
        return len(self.texts)

    def to_dict(self) -> dict:
        return {"name": self.name, "size": self.size, "fingerprint": self.fingerprint, "texts": list(self.texts)}


class Corpus:
    """语料集 / Corpus."""

    def __init__(self, cases: Dict[str, List[str]], version: str = "1.0") -> None:
        self.version = version
        self.cases: Dict[str, Case] = {name: Case(name, texts) for name, texts in cases.items()}

    @classmethod
    def load(cls, path: str) -> "Corpus":
        """从 JSON 加载 / Load from JSON."""
        with open(path, "r", encoding="utf-8") as handle:
            data = json.load(handle)
        return cls(data["cases"], data.get("version", "1.0"))

    @property
    def fingerprint(self) -> str:
        """整集指纹 / Whole-corpus fingerprint."""
        parts = [f"{name}:{case.fingerprint}" for name, case in sorted(self.cases.items())]
        return _sha256("|".join(parts))

    def get(self, name: str) -> Case:
        """取某场景 / Get a scenario."""
        if name not in self.cases:
            raise KeyError(f"unknown case: {name}")
        return self.cases[name]

    def to_dict(self) -> dict:
        return {"version": self.version, "fingerprint": self.fingerprint, "cases": {n: c.to_dict() for n, c in self.cases.items()}}


# 压缩器协议：compress_fn(texts, budget) -> 保留的文本列表
CompressFn = Callable[[Sequence[str], int], Sequence[str]]


def fidelity(original: Sequence[str], kept: Sequence[str]) -> float:
    """保真度（与 axima-benchmark 同定义）/ Fidelity, same definition."""
    kept_units: Set[str] = set()
    for text in kept:
        kept_units |= _units(text)
    scores = []
    for text in original:
        units = _units(text)
        scores.append(len(units & kept_units) / len(units) if units else 1.0)
    return sum(scores) / len(scores) if scores else 0.0


@dataclass
class Score:
    """一个模块在一条语料上的得分 / A module's score on one case."""

    module: str
    case: str
    budget: int
    original: int
    kept: int
    fidelity: float
    reduction: float

    def to_dict(self) -> dict:
        return {
            "module": self.module, "case": self.case, "budget": self.budget,
            "original": self.original, "kept": self.kept,
            "fidelity": round(self.fidelity, 6), "reduction": round(self.reduction, 6),
        }


def evaluate(
    corpus: Corpus,
    modules: Dict[str, CompressFn],
    budget: int,
) -> List[Score]:
    """跨模块评测：所有模块在每条语料上跑同一 budget / Cross-module evaluation."""
    scores: List[Score] = []
    for case_name, case in corpus.cases.items():
        for module_name, compress_fn in modules.items():
            kept = list(compress_fn(case.texts, budget))
            scores.append(Score(
                module=module_name,
                case=case_name,
                budget=budget,
                original=case.size,
                kept=len(kept),
                fidelity=fidelity(case.texts, kept),
                reduction=1.0 - len(kept) / case.size if case.size else 0.0,
            ))
    return scores


def compare(scores: Sequence[Score], case: str) -> List[dict]:
    """某场景下按保真度排序的对比表 / Comparison table for a case, sorted by fidelity."""
    rows = [s.to_dict() for s in scores if s.case == case]
    return sorted(rows, key=lambda r: -r["fidelity"])
