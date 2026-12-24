"""最小数据库引擎 / Minimal database engine.

纯标准库自研嘅系统级技术：B+树索引 + 表存储 + 查询 + 事务（copy-on-write）
+ JSON 持久化。可验证性极强：B+树查找/范围对照 sorted dict、查询对照暴力
扫描、事务原子性、持久化 round-trip。

"再高一层"——用底层数据结构（B+树）构建真正能跑嘅系统。

Standard library only. B+tree index, table storage, query, transactions and
JSON persistence. Every operation is verifiable against a brute-force oracle.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple


# ---------------- B+ Tree ----------------

@dataclass
class _Leaf:
    entries: List[Tuple[Any, Any]] = field(default_factory=list)  # (key, value)
    next: Optional["_Leaf"] = None

    @property
    def is_leaf(self) -> bool:
        return True


@dataclass
class _Internal:
    children: List[Any] = field(default_factory=list)
    keys: List[Any] = field(default_factory=list)

    @property
    def is_leaf(self) -> bool:
        return False


class BPlusTree:
    """B+树索引：有序、分裂、范围查询 / B+tree index with splits and range scan."""

    def __init__(self, order: int = 4) -> None:
        if order < 3:
            raise ValueError("order must be >= 3")
        self.order = order
        self.root: Any = _Leaf()

    def _insert_leaf(self, leaf: _Leaf, key: Any, value: Any) -> Tuple[Any, Any]:
        """插入 leaf，返回 (分裂出的新节点 或 None, 提升的 key 或 None)。"""
        entries = leaf.entries
        idx = 0
        while idx < len(entries) and entries[idx][0] < key:
            idx += 1
        if idx < len(entries) and entries[idx][0] == key:
            entries[idx] = (key, value)  # 更新
            return None, None
        entries.insert(idx, (key, value))
        if len(entries) <= self.order:
            return None, None
        # 分裂：左半留原节点，右半新节点
        mid = len(entries) // 2
        right = _Leaf(entries[mid:])
        leaf.entries = entries[:mid]
        right.next = leaf.next
        leaf.next = right
        return right, right.entries[0][0]

    def insert(self, key: Any, value: Any) -> None:
        """插入键值 / Insert a key-value pair."""
        split, promoted = self._insert_into(self.root, key, value)
        if split is not None:
            self.root = _Internal([self.root, split], [promoted])

    def _insert_into(self, node: Any, key: Any, value: Any) -> Tuple[Any, Any]:
        if node.is_leaf:
            return self._insert_leaf(node, key, value)
        # 找应落入的子节点
        idx = 0
        while idx < len(node.keys) and key >= node.keys[idx]:
            idx += 1
        child = node.children[idx]
        split, promoted = self._insert_into(child, key, value)
        if split is None:
            return None, None
        node.children.insert(idx + 1, split)
        node.keys.insert(idx, promoted)
        if len(node.children) <= self.order:
            return None, None
        # 分裂内部节点
        mid = len(node.keys) // 2
        up_key = node.keys[mid]
        right = _Internal(node.children[mid + 1:], node.keys[mid + 1:])
        node.children = node.children[: mid + 1]
        node.keys = node.keys[:mid]
        return right, up_key

    def get(self, key: Any) -> Optional[Any]:
        """查找 / Lookup by key."""
        node = self.root
        while not node.is_leaf:
            idx = 0
            while idx < len(node.keys) and key >= node.keys[idx]:
                idx += 1
            node = node.children[idx]
        for k, v in node.entries:
            if k == key:
                return v
            if k > key:
                break
        return None

    def range(self, lo: Any, hi: Any) -> List[Tuple[Any, Any]]:
        """范围查询 [lo, hi] / Range scan."""
        node = self.root
        while not node.is_leaf:
            idx = 0
            while idx < len(node.keys) and lo >= node.keys[idx]:
                idx += 1
            node = node.children[idx]
        result: List[Tuple[Any, Any]] = []
        while node is not None:
            for k, v in node.entries:
                if k > hi:
                    return result
                if k >= lo:
                    result.append((k, v))
            node = node.next
        return result

    def to_dict(self) -> dict:
        return {"order": self.order, "all": self.range(float("-inf"), float("inf"))}


# ---------------- 表 / Table ----------------

@dataclass
class Table:
    """内存表 + B+树主键索引 / In-memory table with B+tree primary index."""
    name: str
    primary_key: str
    index: BPlusTree = field(default_factory=BPlusTree)
    rows: Dict[Any, Dict[str, Any]] = field(default_factory=dict)

    def insert(self, row: Dict[str, Any]) -> None:
        key = row.get(self.primary_key)
        if key is None:
            raise ValueError(f"missing primary key: {self.primary_key}")
        self.rows[key] = dict(row)
        self.index.insert(key, dict(row))

    def get(self, key: Any) -> Optional[Dict[str, Any]]:
        return self.rows.get(key)

    def query(self, field_name: str, op: str, value: Any) -> List[Dict[str, Any]]:
        """简单查询：field op value / eq/ne/lt/le/gt/ge."""
        ops = {
            "eq": lambda a, b: a == b, "ne": lambda a, b: a != b,
            "lt": lambda a, b: a < b, "le": lambda a, b: a <= b,
            "gt": lambda a, b: a > b, "ge": lambda a, b: a >= b,
        }
        if op not in ops:
            raise ValueError(f"unknown operator: {op}")
        return [row for row in self.rows.values() if ops[op](row.get(field_name), value)]

    def range_query(self, lo: Any, hi: Any) -> List[Dict[str, Any]]:
        """主键范围查询（走 B+树）/ Primary-key range scan via B+tree."""
        return [row for _, row in self.index.range(lo, hi)]

    def to_dict(self) -> dict:
        return {"name": self.name, "primary_key": self.primary_key, "rows": list(self.rows.values())}


# ---------------- 数据库 / Database ----------------

class Database:
    """数据库：多表 + 事务（copy-on-write）+ 持久化。"""

    def __init__(self) -> None:
        self.tables: Dict[str, Table] = {}
        self._snapshot: Optional[Dict[str, Table]] = None

    def create_table(self, name: str, primary_key: str) -> Table:
        if name in self.tables:
            raise ValueError(f"table exists: {name}")
        self.tables[name] = Table(name, primary_key)
        return self.tables[name]

    def table(self, name: str) -> Table:
        if name not in self.tables:
            raise KeyError(f"no table: {name}")
        return self.tables[name]

    def begin(self) -> None:
        """开始事务（深拷贝快照）/ Begin transaction (deep-copy snapshot)."""
        import copy
        self._snapshot = copy.deepcopy(self.tables)

    def commit(self) -> None:
        """提交事务 / Commit."""
        self._snapshot = None

    def rollback(self) -> bool:
        """回滚事务 / Rollback."""
        if self._snapshot is None:
            return False
        self.tables = self._snapshot
        self._snapshot = None
        return True

    def save(self, path: str) -> None:
        """持久化到 JSON / Persist to JSON."""
        data = {name: table.to_dict() for name, table in self.tables.items()}
        with open(path, "w", encoding="utf-8") as handle:
            json.dump(data, handle, ensure_ascii=False, indent=2)

    @classmethod
    def load(cls, path: str) -> "Database":
        """从 JSON 加载 / Load from JSON."""
        db = cls()
        with open(path, "r", encoding="utf-8") as handle:
            data = json.load(handle)
        for name, tdata in data.items():
            table = db.create_table(name, tdata["primary_key"])
            for row in tdata["rows"]:
                table.insert(row)
        return db

    def to_dict(self) -> dict:
        return {"tables": {n: t.to_dict() for n, t in self.tables.items()}}
