"""经典搜索与索引 / Classic search & indexing.

倒排索引、Trie 前缀树、编辑距离模糊匹配、布尔查询（AND/OR/NOT）。
纯标准库，无模型、无第三方依赖。
Inverted index, Trie, Levenshtein fuzzy match, boolean queries.
Standard library only, no model.

标准库实现，零重依赖 / Standard library only, no heavy deps.
"""

from __future__ import annotations

import re
from collections import defaultdict
from typing import Any, Dict, Iterable, List, Optional, Set, Tuple


def _tokens(text: str) -> List[str]:
    return re.findall(r"[a-z0-9]+|[\u4e00-\u9fff]", text.lower())


class Trie:
    """前缀树 / Prefix trie."""

    def __init__(self) -> None:
        self._children: Dict[str, Any] = {}
        self._end = False

    def insert(self, word: str) -> None:
        node = self
        for ch in word:
            node = node._children.setdefault(ch, Trie())
        node._end = True

    def search(self, prefix: str) -> List[str]:
        """返回所有以 prefix 开头的词 / All words starting with prefix."""
        node = self
        for ch in prefix:
            if ch not in node._children:
                return []
            node = node._children[ch]
        out: List[str] = []
        self._collect(node, prefix, out)
        return out

    def _collect(self, node: "Trie", prefix: str, out: List[str]) -> None:
        if node._end:
            out.append(prefix)
        for ch, child in sorted(node._children.items()):
            child._collect(child, prefix + ch, out)

    def contains(self, word: str) -> bool:
        node = self
        for ch in word:
            if ch not in node._children:
                return False
            node = node._children[ch]
        return node._end


def levenshtein(a: str, b: str) -> int:
    """编辑距离（插入/删除/替换）/ Levenshtein edit distance."""
    if a == b:
        return 0
    if not a:
        return len(b)
    if not b:
        return len(a)
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def fuzzy_search(query: str, candidates: Iterable[str], max_dist: int = 2) -> List[Tuple[str, int]]:
    """模糊匹配，返回 (候选, 距离) 按距离排序 / Fuzzy match sorted by distance."""
    hits = [(c, levenshtein(query, c)) for c in candidates]
    return sorted([(c, d) for c, d in hits if d <= max_dist], key=lambda x: (x[1], x[0]))


class InvertedIndex:
    """倒排索引：doc_id -> 词项，支持 AND/OR/NOT 布尔查询。"""

    def __init__(self) -> None:
        self._postings: Dict[str, Set[str]] = defaultdict(set)
        self._docs: Dict[str, str] = {}

    def add(self, doc_id: str, text: str) -> None:
        self._docs[doc_id] = text
        for t in set(_tokens(text)):
            self._postings[t].add(doc_id)

    def search_term(self, term: str) -> Set[str]:
        return set(self._postings.get(term.lower(), set()))

    def boolean_query(self, expr: str) -> List[str]:
        """布尔查询：AND/OR/NOT + 括号，词项用空格分隔。

        例："cat AND (dog OR bird) NOT fish"。
        Simple recursive-descent parser.
        """
        tokens = re.findall(r"AND|OR|NOT|\(|\)|[^\s()]+", expr)
        pos = [0]

        def primary() -> Set[str]:
            t = tokens[pos[0]]
            pos[0] += 1
            if t == "NOT":
                return set(self._docs) - primary()
            if t == "(":
                res = parse_or()
                if pos[0] < len(tokens) and tokens[pos[0]] == ")":
                    pos[0] += 1
                return res
            return self.search_term(t)

        def parse_and() -> Set[str]:
            res = primary()
            while pos[0] < len(tokens) and tokens[pos[0]] in ("AND", "NOT"):
                op = tokens[pos[0]]
                pos[0] += 1
                if op == "AND":
                    res &= primary()
                else:
                    res -= primary()  # 二元 NOT：A NOT B = A - B
            return res

        def parse_or() -> Set[str]:
            res = parse_and()
            while pos[0] < len(tokens) and tokens[pos[0]] == "OR":
                pos[0] += 1
                res |= parse_and()
            return res

        result = parse_or()
        return sorted(result)


def boolean_query(index: InvertedIndex, expr: str) -> List[str]:
    """便捷入口 / Convenience entry."""
    return index.boolean_query(expr)
