"""零成本知识层 / Zero-cost knowledge layer.

纯标准库实现：实体识别 → 关系抽取 → 三元组图谱 → 图查询，无需模型/API。
每个三元组带来源句，可追溯、可验证。与 axima-rag（检索片段）互补——
本模块抽取「结构化事实」。

Entity recognition → relation extraction → triple graph → graph queries, all
with the standard library. No model/API. Every triple carries its source
sentence for traceability. Complements axima-rag (retrieves fragments).

Standard library only.
"""

from __future__ import annotations

import re
from collections import defaultdict
from dataclasses import asdict, dataclass, field
from typing import Dict, Iterable, List, Sequence, Set, Tuple

# 实体规则 / Entity rules
_EN_PROPER = re.compile(r"\b[A-Z][A-Za-z0-9]*(?:[-\s][A-Z][A-Za-z0-9]*)*\b")
_EN_TERM = re.compile(r"\b[a-z][a-z0-9]*(?:-[a-z0-9]+)+\b")  # bm25, zero-cost
_CJK_RUN = re.compile(r"[\u4e00-\u9fff]{2,8}")
# 关系规则（中文 + 英文）/ Relation patterns
_REL_PATTERNS = [
    ("属于", re.compile(r"(.{1,20}?)\s*属于\s*(.{1,20}?)[。,.；;]?$")),
    ("提供", re.compile(r"(.{1,20}?)\s*提供\s*(.{1,20}?)[。,.；;]?$")),
    ("使用", re.compile(r"(.{1,20}?)\s*使用\s*(.{1,20}?)[。,.；;]?$")),
    ("是", re.compile(r"(.{1,20}?)\s*是\s*(一种|一个)?\s*(.{1,20}?)[。,.；;]?$")),
    ("is", re.compile(r"(.{1,30}?)\s+is\s+(?:a|an|the)?\s*(.{1,30}?)[.。]?$", re.I)),
    ("uses", re.compile(r"(.{1,30}?)\s+uses\s+(.{1,30}?)[.。]?$", re.I)),
    ("provides", re.compile(r"(.{1,30}?)\s+provides\s+(.{1,30}?)[.。]?$", re.I)),
]
_STOP_ENTITIES = {"The", "This", "Axima 系列", "一个", "一种"}
# CJK 连续串里常见的动词/量词前缀，识别实体时剔除（真技术：降噪）
_CJK_STOP = {"提供", "使用", "属于", "是一个", "一种", "一个", "的", "和", "与", "为", "在"}


def _clean_cjk_entity(entity: str) -> str:
    """剥掉开头的动词/量词前缀 / Strip leading verb/classifier prefixes."""
    for stop in sorted(_CJK_STOP, key=len, reverse=True):
        if entity.startswith(stop) and len(entity) > len(stop):
            return entity[len(stop):]
    return entity


@dataclass
class Triple:
    """一条三元组 / A knowledge triple."""

    subject: str
    predicate: str
    object: str
    source: str = ""

    def to_dict(self) -> dict:
        """转为字典 / Convert to a dict."""
        return asdict(self)


def recognize_entities(text: str) -> List[str]:
    """实体识别：专有名词/技术术语/中文名词短语 / Recognize entities."""
    found: List[str] = []
    for match in _EN_PROPER.finditer(text):
        entity = match.group(0).strip()
        if entity and entity not in _STOP_ENTITIES:
            found.append(entity)
    for match in _EN_TERM.finditer(text):
        found.append(match.group(0))
    for match in _CJK_RUN.finditer(text):
        entity = _clean_cjk_entity(match.group(0))
        if entity and entity not in _STOP_ENTITIES:
            found.append(entity)
    # 去重保序 / Dedup keeping order
    seen: Set[str] = set()
    return [e for e in found if not (e in seen or seen.add(e))]


def extract_relations(text: str) -> List[Triple]:
    """关系抽取：模式匹配三元组 / Extract triples by pattern matching."""
    triples: List[Triple] = []
    for predicate, pattern in _REL_PATTERNS:
        for match in pattern.finditer(text):
            groups = [g.strip() for g in match.groups() if g and g.strip()]
            if len(groups) < 2:
                continue
            subject, obj = groups[0], groups[-1]
            if subject and obj and subject != obj:
                triples.append(Triple(subject, predicate, obj, text))
    return triples


class KnowledgeGraph:
    """知识图谱 / Knowledge graph.

    三元组索引 + 三种查询 + 路径查询（A→B→C）。
    """

    def __init__(self) -> None:
        self.triples: List[Triple] = []
        self._by_subject: Dict[str, List[Triple]] = defaultdict(list)
        self._by_object: Dict[str, List[Triple]] = defaultdict(list)
        self._by_predicate: Dict[str, List[Triple]] = defaultdict(list)

    def add(self, triple: Triple) -> None:
        """添加三元组 / Add a triple."""
        self.triples.append(triple)
        self._by_subject[triple.subject].append(triple)
        self._by_object[triple.object].append(triple)
        self._by_predicate[triple.predicate].append(triple)

    def ingest(self, text: str) -> int:
        """从文本抽取并加入图谱，返回新增数 / Extract and ingest, return count."""
        added = 0
        for triple in extract_relations(text):
            self.add(triple)
            added += 1
        return added

    def query(
        self,
        subject: str | None = None,
        predicate: str | None = None,
        object: str | None = None,
    ) -> List[Triple]:
        """按主语/关系/宾语查询 / Query by subject/predicate/object."""
        result = self.triples
        if subject is not None:
            result = [t for t in result if t.subject == subject]
        if predicate is not None:
            result = [t for t in result if t.predicate == predicate]
        if object is not None:
            result = [t for t in result if t.object == object]
        return result

    def path(self, start: str, max_hops: int = 2) -> List[Tuple[str, str, str]]:
        """从起点做多跳路径查询 / Multi-hop path query from a start node."""
        paths: List[Tuple[str, str, str]] = []
        frontier = [(start, "")]
        for _ in range(max_hops):
            next_frontier = []
            for node, _rel in frontier:
                for triple in self._by_subject.get(node, []):
                    paths.append((triple.subject, triple.predicate, triple.object))
                    next_frontier.append((triple.object, triple.predicate))
            frontier = next_frontier
        return paths

    def verify(self, triple: Triple) -> bool:
        """验证三元组确实出自来源句 / Verify a triple's source."""
        if not triple.source:
            return False
        return triple in extract_relations(triple.source)

    def to_dict(self) -> dict:
        """序列化 / Serialize."""
        return {"triples": [t.to_dict() for t in self.triples], "size": len(self.triples)}

    @property
    def size(self) -> int:
        """三元组数量 / Number of triples."""
        return len(self.triples)
