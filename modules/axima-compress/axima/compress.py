"""统一可验证压缩 / Unified verifiable compression.

把 Axima-Flux 的完整机制——双通道保留、近似去重、撤销检测、信息保真——
从对话上下文扩展到代码库、文档、结构化数据。统一接口，结果自带凭证
（保留/丢弃原因 + 覆盖率 + 保真度），可被独立核对。

Extends the full Axima-Flux machinery — dual-channel retention, approximate
dedup, revocation detection and information fidelity — beyond chat context to
code, documents and structured data. One interface; every result carries a
verifiable manifest (keep/drop reasons, coverage, fidelity).

纯标准库 / Standard library only.
"""

from __future__ import annotations

import re
from abc import ABC, abstractmethod
from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

_WORD_RE = re.compile(r"[a-z0-9]+")
_STOPWORDS = {
    "the", "a", "an", "of", "and", "or", "to", "in", "is", "it", "for",
    "的", "了", "是", "和", "在", "与", "这", "那", "有", "也",
}
_CODE_DEF_RE = re.compile(r"^(async\s+def|def|class|function|fn)\b")
_REVOKE_MARKERS = (
    "但是", "然而", "不过", "实际上", "更正", "推翻", "改为", "注意：", "注意:",
    "instead", "however", "actually", "correction", "revised", "superseded",
)


def _info_units(text: str) -> Set[str]:
    """信息单元：英文按词、中文按字（去停用词）/ Information units."""
    words = [w for w in _WORD_RE.findall(text.lower()) if w not in _STOPWORDS]
    cjk = [ch for ch in text if "\u4e00" <= ch <= "\u9fff" and ch not in _STOPWORDS]
    return set(words + cjk)


def _fingerprint(text: str) -> str:
    """归一化指纹，用于近似去重 / Normalized fingerprint for dedup."""
    return re.sub(r"\s+", "", text.lower())


def _is_revocation(text: str) -> bool:
    """是否包含撤销/覆盖标记 / Whether text revokes prior content."""
    lowered = text.lower()
    return any(marker in lowered for marker in _REVOKE_MARKERS)


@dataclass
class Item:
    """一个可压缩单元 / A compressible unit."""

    id: str
    text: str
    weight: float = 1.0
    value: Any = None

    def to_dict(self) -> Dict[str, Any]:
        """转为字典 / Convert to a dict."""
        return asdict(self)


@dataclass
class CompressionTrace:
    """压缩决策轨迹 / Compression decision trace.

    记录每个保留项的理由（critical / score）与每个丢弃项的理由
    （revoked / duplicate / score），让压缩过程可审计。
    """

    kept_reasons: Dict[str, str] = field(default_factory=dict)
    dropped_reasons: Dict[str, str] = field(default_factory=dict)
    dedup_count: int = 0
    revoked_ids: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """转为字典 / Convert to a dict."""
        return asdict(self)


@dataclass
class CompressResult:
    """压缩结果（自带凭证）/ Compression result with a manifest."""

    kept: List[Item]
    dropped_ids: List[str]
    budget: int
    strategy: str
    trace: Optional[CompressionTrace] = None

    @property
    def coverage(self) -> float:
        """保留覆盖率 / Retention coverage."""
        total = len(self.kept) + len(self.dropped_ids)
        return len(self.kept) / total if total else 0.0

    @property
    def reduction(self) -> float:
        """压缩掉的比例 / Ratio removed."""
        return 1.0 - self.coverage

    def text(self, sep: str = "\n") -> str:
        """把保留单元拼成文本 / Join kept units into text."""
        return sep.join(item.text for item in self.kept)

    def kept_ids(self) -> List[str]:
        """保留单元的 id 列表 / Ids of kept units."""
        return [item.id for item in self.kept]

    def to_dict(self) -> Dict[str, Any]:
        """序列化（含凭证）/ Serialize with manifest."""
        data: Dict[str, Any] = {
            "kept": [item.to_dict() for item in self.kept],
            "dropped_ids": list(self.dropped_ids),
            "budget": self.budget,
            "strategy": self.strategy,
            "coverage": self.coverage,
        }
        if self.trace is not None:
            data["trace"] = self.trace.to_dict()
        return data


class Compressor(ABC):
    """统一压缩接口 / Unified compression interface."""

    @abstractmethod
    def compress(self, items: Sequence[Item], budget: int) -> CompressResult:
        """压缩到至多 budget 个单元 / Compress to at most ``budget`` units."""
        raise NotImplementedError


class ScoreCompressor(Compressor):
    """确定性评分竞争压缩器（基础版）/ Deterministic score-competition compressor."""

    def __init__(self, strategy: str = "score") -> None:
        self.strategy = strategy

    def compress(self, items: Sequence[Item], budget: int) -> CompressResult:
        """执行压缩 / Run compression."""
        if budget < 0:
            raise ValueError("budget must be >= 0")
        ranked = sorted(enumerate(items), key=lambda pair: (-pair[1].weight, pair[0]))
        keep_positions = {idx for idx, _ in ranked[:budget]}
        kept = [item for idx, item in enumerate(items) if idx in keep_positions]
        dropped = [item.id for idx, item in enumerate(items) if idx not in keep_positions]
        return CompressResult(kept, dropped, budget, self.strategy)


class FluxCompressor(Compressor):
    """完整机制压缩器 / Full-mechanism compressor.

    四阶段：撤销检测 → 近似去重 → 双通道保留（关键项 + 评分竞争）→ 原序输出。
    Four stages: revocation → dedup → dual-channel retention → original-order output.
    """

    def __init__(
        self,
        strategy: str = "flux",
        critical_threshold: float = 2.0,
        dedup: bool = True,
        revoke: bool = True,
    ) -> None:
        self.strategy = strategy
        self.critical_threshold = critical_threshold
        self.dedup = dedup
        self.revoke = revoke

    def compress(self, items: Sequence[Item], budget: int) -> CompressResult:
        """执行四阶段压缩 / Run the four-stage compression."""
        if budget < 0:
            raise ValueError("budget must be >= 0")
        trace = CompressionTrace()
        position = {item.id: idx for idx, item in enumerate(items)}

        # 阶段 1：撤销检测——撤销项推翻其前面最近的未撤销项
        active: List[Item] = []
        revoked: Set[str] = set()
        for item in items:
            if self.revoke and _is_revocation(item.text):
                for previous in reversed(active):
                    if previous.id not in revoked:
                        revoked.add(previous.id)
                        trace.dropped_reasons[previous.id] = "revoked"
                        break
            active.append(item)
        trace.revoked_ids = sorted(revoked)

        # 阶段 2：近似去重——指纹相同只保留首个
        seen: Set[str] = set()
        deduped: List[Item] = []
        for item in active:
            if item.id in revoked:
                continue
            fingerprint = _fingerprint(item.text)
            if self.dedup and fingerprint in seen:
                trace.dropped_reasons[item.id] = "duplicate"
                trace.dedup_count += 1
                continue
            seen.add(fingerprint)
            deduped.append(item)

        # 阶段 3：双通道保留——关键项通道 + 评分竞争通道
        critical = [item for item in deduped if item.weight >= self.critical_threshold]
        others = [item for item in deduped if item.weight < self.critical_threshold]
        by_weight = lambda item: (-item.weight, position.get(item.id, 0))

        selected: Set[str] = set()
        for item in sorted(critical, key=by_weight)[:budget]:
            selected.add(item.id)
            trace.kept_reasons[item.id] = "critical"
        remaining = budget - len(selected)
        if remaining > 0:
            for item in sorted(others, key=by_weight)[:remaining]:
                selected.add(item.id)
                trace.kept_reasons[item.id] = "score"

        # 阶段 4：按原始顺序输出，补齐丢弃理由
        kept = [item for item in items if item.id in selected]
        dropped = [item.id for item in items if item.id not in selected]
        for item_id in dropped:
            trace.dropped_reasons.setdefault(item_id, "score")
        return CompressResult(kept, dropped, budget, self.strategy, trace)


@dataclass
class VerificationReport:
    """可验证报告 / Verification report."""

    source_count: int
    kept_count: int
    coverage: float
    subset_ok: bool
    unique_ok: bool
    passed: bool
    fidelity: Optional[float] = None

    def to_dict(self) -> Dict[str, Any]:
        """转为字典 / Convert to a dict."""
        return asdict(self)


def fidelity(result: CompressResult, items: Sequence[Item]) -> float:
    """信息保真度：被丢弃项的信息有多少被保留项覆盖 / Information fidelity.

    对每个丢弃项，计算其信息单元出现在保留项中的比例，再取平均。
    1.0 表示丢弃的信息全部被覆盖（无损），0.0 表示完全丢失。
    """
    kept_units: Set[str] = set()
    for item in result.kept:
        kept_units |= _info_units(item.text)
    dropped = [item for item in items if item.id in set(result.dropped_ids)]
    if not dropped:
        return 1.0
    scores: List[float] = []
    for item in dropped:
        units = _info_units(item.text)
        if not units:
            scores.append(1.0)
        else:
            scores.append(len(units & kept_units) / len(units))
    return sum(scores) / len(scores)


def verify(
    result: CompressResult,
    source_ids: Sequence[str],
    min_coverage: float = 0.0,
    source_items: Optional[Sequence[Item]] = None,
    min_fidelity: float = 0.0,
) -> VerificationReport:
    """独立核对压缩结果 / Independently verify a compression result."""
    source = set(source_ids)
    kept = result.kept_ids()
    subset_ok = all(item_id in source for item_id in kept)
    unique_ok = len(kept) == len(set(kept))
    coverage = result.coverage
    fidelity_score = fidelity(result, source_items) if source_items is not None else None
    fidelity_ok = fidelity_score is None or fidelity_score >= min_fidelity
    passed = subset_ok and unique_ok and coverage >= min_coverage and fidelity_ok
    return VerificationReport(
        source_count=len(source),
        kept_count=len(kept),
        coverage=coverage,
        subset_ok=subset_ok,
        unique_ok=unique_ok,
        passed=passed,
        fidelity=fidelity_score,
    )


# ---- 场景适配器 / Scenario adapters -------------------------------------

def _code_weight(line: str) -> float:
    """代码行评分：定义最高、注释最低 / Score code lines."""
    stripped = line.strip()
    if not stripped:
        return 0.0
    if stripped.startswith("#") or stripped.startswith("//"):
        return 0.1
    if _CODE_DEF_RE.match(stripped):
        return 3.0
    if stripped.startswith(("import ", "from ")):
        return 1.0
    return 1.0


def code_items(source: str) -> List[Item]:
    """把源码切成带评分的行单元 / Split source into scored line units."""
    lines = source.splitlines()
    return [Item(f"L{i + 1}", line, _code_weight(line), line) for i, line in enumerate(lines)]


def compress_code(source: str, budget: int) -> CompressResult:
    """压缩代码库：优先保留函数/类定义 / Compress code, keeping defs first."""
    return FluxCompressor("code").compress(code_items(source), budget)


def _doc_weight(sentence: str) -> float:
    """句子评分：英文按词、中文按字，去重单元数为主 / Score by information."""
    units = _info_units(sentence)
    return float(len(units)) + sum(1 for ch in sentence if ch.isalnum()) * 0.05


def document_items(text: str) -> List[Item]:
    """把文档切成句子单元 / Split document into sentence units."""
    parts = [p.strip() for p in re.split(r"(?<=[。！？.!?])\s*", text) if p.strip()]
    return [Item(f"S{i + 1}", part, _doc_weight(part), part) for i, part in enumerate(parts)]


def compress_document(text: str, budget: int) -> CompressResult:
    """压缩文档：优先保留高信息量句子 / Compress doc, keeping informative sentences."""
    return FluxCompressor("document").compress(document_items(text), budget)


def _flatten(obj: Any, prefix: str = "") -> List[Tuple[str, Any]]:
    """递归展平嵌套数据为 (路径, 叶子值) / Flatten nested data to (path, leaf)."""
    out: List[Tuple[str, Any]] = []
    if isinstance(obj, dict):
        for key, value in obj.items():
            path = f"{prefix}.{key}" if prefix else str(key)
            if isinstance(value, (dict, list)):
                out.extend(_flatten(value, path))
            else:
                out.append((path, value))
    elif isinstance(obj, list):
        for i, value in enumerate(obj):
            path = f"{prefix}.{i}" if prefix else str(i)
            if isinstance(value, (dict, list)):
                out.extend(_flatten(value, path))
            else:
                out.append((path, value))
    else:
        out.append((prefix, obj))
    return out


def _struct_weight(path: str, value: Any) -> float:
    """结构化字段评分：关键字段名加权 / Score fields, boosting key names."""
    weight = 1.0
    lowered = path.lower()
    if any(key in lowered for key in ("id", "name", "title", "key", "type")):
        weight += 2.0
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        weight += 0.5
    return weight


def structured_items(data: Dict[str, Any]) -> List[Item]:
    """把结构化数据切成字段单元 / Split structured data into field units."""
    return [
        Item(path, str(value), _struct_weight(path, value), value)
        for path, value in _flatten(data)
    ]


def compress_structured(data: Dict[str, Any], budget: int) -> CompressResult:
    """压缩结构化数据：优先保留关键字段 / Compress data, keeping key fields."""
    return FluxCompressor("structured").compress(structured_items(data), budget)


def rebuild_structured(result: CompressResult) -> Dict[str, Any]:
    """把压缩结果重建为嵌套字典 / Rebuild a nested dict from a result."""
    out: Dict[str, Any] = {}
    for item in result.kept:
        parts = item.id.split(".")
        cursor = out
        for part in parts[:-1]:
            cursor = cursor.setdefault(part, {})
        cursor[parts[-1]] = item.value if item.value is not None else item.text
    return out
