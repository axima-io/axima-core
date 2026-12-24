"""结构化数据压缩（类型保真）/ Schema-aware data compression with type fidelity.

把嵌套 dict/list 压成「字段路径 → 值」的扁平列表，关键字段（id/name/key…）
加权；重建时用路径段携带的容器类型信息恢复 list，避免把 list 索引变成
dict 键、丢失类型。纯标准库。

Flattens nested dict/list into path→value units with key-field boosting, and
rebuilds with container-type info carried in paths so lists stay lists (not
dicts with numeric keys). Standard library only.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Tuple

# 路径段类型标记：d=dict, l=list（用于重建时恢复容器类型）
_SEG = "d"
_LEG = "l"
# 段内分隔符用 |，段间用 :，避免键内的 . 与路径连接符混淆
_INNER = "|"


@dataclass
class Field:
    """一个字段单元 / A field unit."""

    path: str          # 显示路径，如 meta.tags.0
    typed_path: str    # 带容器类型的路径，如 d:meta.d:tags.l:0
    value: Any
    weight: float = 1.0

    def to_dict(self) -> dict:
        """转为字典 / Convert to a dict."""
        return {"path": self.path, "typed_path": self.typed_path, "value": self.value, "weight": self.weight}


@dataclass
class DataResult:
    """压缩结果 / Compression result."""

    kept: List[Field] = field(default_factory=list)
    dropped: List[Field] = field(default_factory=list)

    @property
    def coverage(self) -> float:
        """保留覆盖率 / Retention coverage."""
        total = len(self.kept) + len(self.dropped)
        return len(self.kept) / total if total else 0.0

    def to_dict(self) -> dict:
        """转为字典 / Convert to a dict."""
        return {"kept": [f.to_dict() for f in self.kept], "dropped": [f.to_dict() for f in self.dropped], "coverage": self.coverage}


def _weight(path: str, value: Any) -> float:
    """关键字段加权 / Boost key fields."""
    lowered = path.lower()
    weight = 1.0
    if any(k in lowered for k in ("id", "name", "title", "key", "type", "version")):
        weight += 2.0
    if isinstance(value, bool):
        weight += 0.5
    elif isinstance(value, (int, float)):
        weight += 0.5
    return weight


def _walk(obj: Any, display: str, typed: str, out: List[Field]) -> None:
    """递归展平，路径携带容器类型 / Recursively flatten with container-type paths."""
    if isinstance(obj, dict):
        for key, value in obj.items():
            d = f"{display}.{key}" if display else str(key)
            t = f"{typed}:{_SEG}{_INNER}{key}" if typed else f"{_SEG}{_INNER}{key}"
            if isinstance(value, (dict, list)):
                _walk(value, d, t, out)
            else:
                out.append(Field(d, t, value, _weight(str(key), value)))
    elif isinstance(obj, list):
        for idx, value in enumerate(obj):
            d = f"{display}.{idx}" if display else str(idx)
            t = f"{typed}:{_LEG}{_INNER}{idx}" if typed else f"{_LEG}{_INNER}{idx}"
            if isinstance(value, (dict, list)):
                _walk(value, d, t, out)
            else:
                out.append(Field(d, t, value, _weight(display.split(".")[-1] if display else "", value)))


def flatten(data: Dict[str, Any]) -> List[Field]:
    """展平结构化数据 / Flatten structured data."""
    out: List[Field] = []
    _walk(data, "", "", out)
    return out


def compress_data(data: Dict[str, Any], budget: int) -> DataResult:
    """压缩：按权重竞争保留前 budget 个字段 / Compress to top-budget fields."""
    if budget < 0:
        raise ValueError("budget must be >= 0")
    fields = flatten(data)
    ranked = sorted(enumerate(fields), key=lambda pair: (-pair[1].weight, pair[0]))
    keep_idx = {idx for idx, _ in ranked[:budget]}
    kept = [f for i, f in enumerate(fields) if i in keep_idx]
    dropped = [f for i, f in enumerate(fields) if i not in keep_idx]
    return DataResult(kept, dropped)


def _set_path(root: Any, segments: List[Tuple[str, str]], value: Any) -> None:
    """按带类型路径写入，恢复 dict/list 容器 / Write by typed path, restoring containers."""
    cursor = root
    for i, (kind, key) in enumerate(segments):
        last = i == len(segments) - 1
        if last:
            if kind == _LEG:
                idx = int(key)
                while len(cursor) <= idx:
                    cursor.append(None)
                cursor[idx] = value
            else:
                cursor[key] = value
        else:
            next_kind = segments[i + 1][0]
            if kind == _LEG:
                idx = int(key)
                while len(cursor) <= idx:
                    cursor.append([] if next_kind == _LEG else {})
                cursor = cursor[idx]
            else:
                if key not in cursor:
                    cursor[key] = [] if next_kind == _LEG else {}
                cursor = cursor[key]


def rebuild(result: DataResult) -> Dict[str, Any]:
    """重建为嵌套 dict/list，类型保真 / Rebuild nested dict/list with type fidelity."""
    root: Dict[str, Any] = {}
    for field_unit in result.kept:
        segments = []
        for part in field_unit.typed_path.split(":"):
            kind, key = part.split(_INNER, 1)
            segments.append((kind, key))
        _set_path(root, segments, field_unit.value)
    return root


def verify_structure(result: DataResult, original: Dict[str, Any]) -> bool:
    """验证保留值与原始一致且重建保真 / Verify kept values match original and rebuild is faithful."""
    originals = {f.path: f.value for f in flatten(original)}
    for field_unit in result.kept:
        if field_unit.path not in originals:
            return False
        expected = originals[field_unit.path]
        if type(field_unit.value) is not type(expected) or field_unit.value != expected:
            return False
    # 重建后每个字段的值必须与保留字段一致（防重建过程类型丢失）
    rebuilt = rebuild(result)
    for field_unit in result.kept:
        cursor: Any = rebuilt
        for part in field_unit.typed_path.split(":"):
            kind, key = part.split(_INNER, 1)
            try:
                cursor = cursor[int(key)] if kind == _LEG else cursor[key]
            except (KeyError, IndexError, TypeError):
                return False
        if type(cursor) is not type(field_unit.value) or cursor != field_unit.value:
            return False
    return True
