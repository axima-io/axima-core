"""本地优先可验证同步 / Local-first verifiable sync (CRDTs).

无中心服务器、无需协调：任意副本以任意顺序合并都收敛到同一状态。
merge 满足交换律、结合律、幂等律（强最终一致），并可用状态指纹验证收敛。
No central server, no coordination: any replicas merged in any order converge
to the same state. merge is commutative, associative and idempotent (strong
eventual consistency), with state fingerprints to verify convergence.

标准库实现，零重依赖 / Standard library only, no heavy deps.
"""

from __future__ import annotations

import hashlib
import json
from typing import Any, Dict, Iterable, List, Optional, Tuple


def _fingerprint(obj: Any) -> str:
    data = json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(data.encode("utf-8")).hexdigest()


class GCounter:
    """只增计数器 / Grow-only counter. merge 取各副本最大值。"""

    def __init__(self, replica: str = "") -> None:
        self.replica = replica
        self._counts: Dict[str, int] = {}

    def increment(self, by: int = 1) -> None:
        if by < 0:
            raise ValueError("GCounter only increments")
        if self.replica:
            self._counts[self.replica] = self._counts.get(self.replica, 0) + by

    @property
    def value(self) -> int:
        return sum(self._counts.values())

    def merge(self, other: "GCounter") -> "GCounter":
        out = GCounter(self.replica)
        out._counts = {k: max(self._counts.get(k, 0), other._counts.get(k, 0))
                       for k in set(self._counts) | set(other._counts)}
        return out

    def to_dict(self) -> Dict[str, Any]:
        return {"counts": dict(sorted(self._counts.items()))}

    @classmethod
    def from_dict(cls, data: Dict[str, Any], replica: str = "") -> "GCounter":
        c = cls(replica)
        c._counts = {str(k): int(v) for k, v in data.get("counts", {}).items()}
        return c

    @property
    def fingerprint(self) -> str:
        return _fingerprint(self.to_dict())


class PNCounter:
    """正负计数器（可增可减）/ Positive-negative counter."""

    def __init__(self, replica: str = "") -> None:
        self.replica = replica
        self.p = GCounter(replica)
        self.n = GCounter(replica)

    def increment(self, by: int = 1) -> None:
        if by < 0:
            self.decrement(-by)
        else:
            self.p.increment(by)

    def decrement(self, by: int = 1) -> None:
        if by < 0:
            self.increment(-by)
        else:
            self.n.increment(by)

    @property
    def value(self) -> int:
        return self.p.value - self.n.value

    def merge(self, other: "PNCounter") -> "PNCounter":
        out = PNCounter(self.replica)
        out.p = self.p.merge(other.p)
        out.n = self.n.merge(other.n)
        return out

    def to_dict(self) -> Dict[str, Any]:
        return {"p": self.p.to_dict(), "n": self.n.to_dict()}

    @classmethod
    def from_dict(cls, data: Dict[str, Any], replica: str = "") -> "PNCounter":
        c = cls(replica)
        c.p = GCounter.from_dict(data.get("p", {}), replica)
        c.n = GCounter.from_dict(data.get("n", {}), replica)
        return c

    @property
    def fingerprint(self) -> str:
        return _fingerprint(self.to_dict())


class LWWRegister:
    """Last-Write-Wins 寄存器，用 (timestamp, replica) 确定性打破平局。"""

    def __init__(self, replica: str = "") -> None:
        self.replica = replica
        self._value: Any = None
        self._stamp: Tuple[int, str] = (0, "")

    def set(self, value: Any, timestamp: Optional[int] = None) -> None:
        ts = timestamp if timestamp is not None else (self._stamp[0] + 1)
        cand = (ts, self.replica)
        if cand >= self._stamp:
            self._value = value
            self._stamp = cand

    @property
    def value(self) -> Any:
        return self._value

    def merge(self, other: "LWWRegister") -> "LWWRegister":
        out = LWWRegister(self.replica)
        if other._stamp > self._stamp:
            out._value, out._stamp = other._value, other._stamp
        elif self._stamp > other._stamp:
            out._value, out._stamp = self._value, self._stamp
        else:
            # 同 stamp 时取更大 value 的确定性字符串表示（保证交换律）
            out._stamp = self._stamp
            a, b = _fingerprint(self._value), _fingerprint(other._value)
            out._value = other._value if b > a else self._value
        return out

    def to_dict(self) -> Dict[str, Any]:
        return {"value": self._value, "stamp": [self._stamp[0], self._stamp[1]]}

    @classmethod
    def from_dict(cls, data: Dict[str, Any], replica: str = "") -> "LWWRegister":
        r = cls(replica)
        r._value = data.get("value")
        st = data.get("stamp", [0, ""])
        r._stamp = (int(st[0]), str(st[1]))
        return r

    @property
    def fingerprint(self) -> str:
        return _fingerprint(self.to_dict())


class ORSet:
    """Observed-Remove Set：add/remove 不丢并发添加，merge 为标签集差。"""

    def __init__(self, replica: str = "") -> None:
        self.replica = replica
        self._adds: Dict[Any, List[str]] = {}
        self._removes: List[str] = []
        self._counter = 0

    def add(self, item: Any) -> str:
        self._counter += 1
        tag = f"{self.replica}:{self._counter}"
        self._adds.setdefault(item, []).append(tag)
        return tag

    def remove(self, item: Any) -> None:
        self._removes.extend(self._adds.get(item, []))
        self._adds.pop(item, None)

    def __contains__(self, item: Any) -> bool:
        return bool(self._adds.get(item))

    @property
    def value(self) -> List[Any]:
        return sorted(self._adds.keys(), key=lambda x: _fingerprint(x))

    def merge(self, other: "ORSet") -> "ORSet":
        out = ORSet(self.replica)
        removed = set(self._removes) | set(other._removes)
        for item in set(self._adds) | set(other._adds):
            tags = [t for t in set(self._adds.get(item, [])) | set(other._adds.get(item, []))
                    if t not in removed]
            if tags:
                out._adds[item] = sorted(tags)
        out._removes = sorted(removed)
        out._counter = max(self._counter, other._counter)
        return out

    def to_dict(self) -> Dict[str, Any]:
        return {
            "adds": {_fingerprint(k): [k, sorted(v)] for k, v in self._adds.items()},
            "removes": sorted(set(self._removes)),
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any], replica: str = "") -> "ORSet":
        s = cls(replica)
        for _, (k, tags) in data.get("adds", {}).items():
            s._adds[k] = list(tags)
        s._removes = list(data.get("removes", []))
        return s

    @property
    def fingerprint(self) -> str:
        return _fingerprint(self.to_dict())


class RGA:
    """Replicated Growable Array（文本/序列 CRDT），确定性全序插入。"""

    def __init__(self, replica: str = "") -> None:
        self.replica = replica
        # 节点：id -> (value, left_id)，其中 left_id=None 表示头
        self._nodes: Dict[Tuple[int, str], Tuple[Any, Optional[Tuple[int, str]]]] = {}
        self._clock = 0

    def insert_after(self, left_id: Optional[Tuple[int, str]], value: Any) -> Tuple[int, str]:
        self._clock += 1
        node_id = (self._clock, self.replica)
        self._nodes[node_id] = (value, left_id)
        return node_id

    @property
    def head(self) -> Optional[Tuple[int, str]]:
        return None

    def value(self) -> List[Any]:
        """按 RGA 规则遍历：从虚拟头出发，同 left 下按 id 降序（新插入在前）。"""
        children: Dict[Optional[Tuple[int, str]], List[Tuple[int, str]]] = {}
        for nid, (_v, left) in self._nodes.items():
            children.setdefault(left, []).append(nid)
        result: List[Any] = []
        stack = sorted(children.get(None, []), reverse=True)
        while stack:
            nid = stack.pop(0)
            result.append(self._nodes[nid][0])
            kids = sorted(children.get(nid, []), reverse=True)
            stack = kids + stack
        return result

    def text(self) -> str:
        return "".join(str(x) for x in self.value())

    def merge(self, other: "RGA") -> "RGA":
        out = RGA(self.replica)
        out._nodes = dict(self._nodes)
        out._nodes.update(other._nodes)
        out._clock = max(self._clock, other._clock)
        return out

    def to_dict(self) -> Dict[str, Any]:
        items = sorted(self._nodes.items(), key=lambda kv: (kv[0][0], kv[0][1]))
        return {"nodes": [[list(k), v, list(l) if l else None] for k, (v, l) in items]}

    @classmethod
    def from_dict(cls, data: Dict[str, Any], replica: str = "") -> "RGA":
        r = cls(replica)
        for entry in data.get("nodes", []):
            k = (int(entry[0][0]), str(entry[0][1]))
            l = (int(entry[2][0]), str(entry[2][1])) if entry[2] else None
            r._nodes[k] = (entry[1], l)
        return r

    @property
    def fingerprint(self) -> str:
        return _fingerprint(self.to_dict())


def sync_replicas(states: Iterable[Dict[str, Any]], replica: str = "", order: Optional[List[int]] = None) -> Dict[str, Any]:
    """把多个副本的状态按指定（或任意）顺序合并，返回收敛状态。

    用于验证强最终一致性：任意顺序的结果 fingerprint 相同。
    Merge multiple replica states in any order; result fingerprint is order-independent.
    """
    items = list(states)
    idxs = order if order is not None else list(range(len(items)))
    acc = GCounter.from_dict({}, replica)
    for i in idxs:
        acc = acc.merge(GCounter.from_dict(items[i], replica))
    return acc.to_dict()
