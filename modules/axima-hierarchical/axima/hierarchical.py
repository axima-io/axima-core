"""分层压缩 / Hierarchical compression.

把内容切成带层级的单元（L0 骨架 → L1 要点 → L2 细节），budget 决定展开
到哪一层：budget 小只睇骨架，budget 大逐层展开。关键性质——渐进一致性：
低 budget 嘅视图系高 budget 嘅前缀（只增不减、不重排）。纯标准库。

Splits content into levels (L0 skeleton → L1 key points → L2 detail); budget
controls how deep to expand. Key property: monotonic inclusion — units kept at
a low budget are never dropped at a higher budget (order preserved; strict
sequence-prefix is impossible when levels interleave, so we verify set inclusion).

Standard library only.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Dict, List, Sequence

_HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")
_DEF_RE = re.compile(r"^\s*(async\s+def|def|class)\s+")
_LIST_RE = re.compile(r"^\s*([-*+]|\d+\.)\s+")


@dataclass
class LeveledUnit:
    """一个带层级的单元 / A level-tagged unit."""
    text: str
    level: int  # 0=骨架, 1=要点, 2=细节
    order: int

    def to_dict(self) -> dict:
        return {"text": self.text, "level": self.level, "order": self.order}


@dataclass
class HierarchicalView:
    """某 budget 下的视图 / A view at a given budget."""
    budget: int
    units: List[LeveledUnit]

    @property
    def text(self) -> str:
        return "\n".join(u.text for u in self.units)

    @property
    def max_level(self) -> int:
        return max((u.level for u in self.units), default=-1)

    def to_dict(self) -> dict:
        return {"budget": self.budget, "units": [u.to_dict() for u in self.units], "max_level": self.max_level}


def build_levels(text: str) -> List[LeveledUnit]:
    """把文本切成层级单元 / Split text into level-tagged units.

    - Markdown 标题 / def-class 行 → L0（骨架）
    - 列表项 / 短句 → L1（要点）
    - 其余（正文/长句）→ L2（细节）
    """
    units: List[LeveledUnit] = []
    for idx, raw in enumerate(text.splitlines()):
        if not raw.strip():
            continue
        if _HEADING_RE.match(raw) or _DEF_RE.match(raw):
            level = 0
        elif _LIST_RE.match(raw) or len(raw.strip()) <= 20:
            level = 1
        else:
            level = 2
        units.append(LeveledUnit(raw.rstrip(), level, idx))
    return units


def compress_at_level(units: Sequence[LeveledUnit], budget: int) -> HierarchicalView:
    """按 budget 展开到某层 / Expand to a level based on budget.

    优先保留低层级（骨架），再逐层补；同层按原序。budget 是单元数上限。
    """
    if budget < 0:
        raise ValueError("budget must be >= 0")
    # 按 (level, order) 排序：先骨架后细节，同层保原序
    ranked = sorted(units, key=lambda u: (u.level, u.order))
    selected = ranked[:budget]
    # 输出按原始 order 排列，保证渐进一致性（前缀性质）
    selected_sorted = sorted(selected, key=lambda u: u.order)
    return HierarchicalView(budget, selected_sorted)


def progressive(units: Sequence[LeveledUnit], budgets: Sequence[int]) -> List[HierarchicalView]:
    """返回多个 budget 的渐进视图 / Progressive views for multiple budgets."""
    return [compress_at_level(units, b) for b in budgets]


def verify_progressive(views: Sequence[HierarchicalView]) -> bool:
    """验证单调包含：budget 递增，低 budget 的单元集合是高 budget 的子集。

    Note: 「原文顺序」与「严格序列前缀」在层级交错时数学上不能同时满足，
    因此这里验证的是集合包含（单调不丢失），并保留原文顺序输出。
    """
    ordered = sorted(views, key=lambda v: v.budget)
    for i in range(1, len(ordered)):
        prev = {u.order for u in ordered[i - 1].units}
        curr = {u.order for u in ordered[i].units}
        if not prev <= curr:
            return False
    return True
