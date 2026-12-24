"""确定性数据结构库 / Deterministic data structures.

纯标准库实现四个计算机科学经典数据结构，确定性、可验证、零依赖：
- MerkleTree：可验证数据完整性（proof/audit 的底层）
- BloomFilter：概率成员查询（无假阴性）
- ConsistentHash：分布式分片（最小迁移）
- HyperLogLog：大规模基数估计（近似但确定性）

Standard library only, deterministic, verifiable.
"""

from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass
from typing import Any, Dict, Iterable, List, Sequence, Tuple


def _sha256(data: bytes) -> bytes:
    return hashlib.sha256(data).digest()


# ---------------- Merkle Tree ----------------

@dataclass
class MerkleProof:
    """Merkle 包含证明 / Merkle inclusion proof."""
    leaf_index: int
    leaf_hash: bytes
    siblings: List[bytes]
    root: bytes

    def to_dict(self) -> dict:
        return {
            "leaf_index": self.leaf_index,
            "leaf_hash": self.leaf_hash.hex(),
            "siblings": [s.hex() for s in self.siblings],
            "root": self.root.hex(),
        }


class MerkleTree:
    """Merkle 树：可验证完整性 / Verifiable integrity tree."""

    def __init__(self, leaves: Sequence[bytes]) -> None:
        if not leaves:
            raise ValueError("leaves must not be empty")
        self.leaves = [ _sha256(b"\x00" + leaf) for leaf in leaves ]  # 域分隔
        self.levels: List[List[bytes]] = [self.leaves]
        while len(self.levels[-1]) > 1:
            level = self.levels[-1]
            parents = []
            for i in range(0, len(level), 2):
                left = level[i]
                right = level[i + 1] if i + 1 < len(level) else left
                parents.append(_sha256(b"\x01" + left + right))
            self.levels.append(parents)

    @property
    def root(self) -> bytes:
        return self.levels[-1][0]

    def proof(self, index: int) -> MerkleProof:
        """生成包含证明 / Generate inclusion proof."""
        if index < 0 or index >= len(self.leaves):
            raise IndexError("leaf index out of range")
        siblings: List[bytes] = []
        idx = index
        for level in self.levels[:-1]:
            sibling_idx = idx ^ 1
            siblings.append(level[sibling_idx] if sibling_idx < len(level) else level[idx])
            idx //= 2
        return MerkleProof(index, self.leaves[index], siblings, self.root)

    @staticmethod
    def verify(proof: MerkleProof) -> bool:
        """验证包含证明 / Verify an inclusion proof."""
        current = proof.leaf_hash
        idx = proof.leaf_index
        for sibling in proof.siblings:
            if idx % 2 == 0:
                current = _sha256(b"\x01" + current + sibling)
            else:
                current = _sha256(b"\x01" + sibling + current)
            idx //= 2
        return current == proof.root

    def to_dict(self) -> dict:
        return {"leaf_count": len(self.leaves), "root": self.root.hex()}


# ---------------- Bloom Filter ----------------

class BloomFilter:
    """Bloom Filter：概率成员查询，无假阴性 / No false negatives."""

    def __init__(self, capacity: int, fp_rate: float = 0.01) -> None:
        if capacity < 1 or not 0 < fp_rate < 1:
            raise ValueError("invalid capacity or fp_rate")
        self.capacity = capacity
        self.size = max(1, int(-capacity * math.log(fp_rate) / (math.log(2) ** 2)))
        self.num_hashes = max(1, int((self.size / capacity) * math.log(2)))
        self.bits = bytearray(self.size)

    def _hashes(self, item: str) -> Iterable[int]:
        digest = _sha256(item.encode("utf-8"))
        for i in range(self.num_hashes):
            chunk = _sha256(digest + i.to_bytes(4, "big"))
            yield int.from_bytes(chunk[:8], "big") % self.size

    def add(self, item: str) -> None:
        for idx in self._hashes(item):
            self.bits[idx // 8] |= 1 << (idx % 8)

    def contains(self, item: str) -> bool:
        """可能假阳性，绝不假阴性 / Possible false positive, never false negative."""
        return all(self.bits[idx // 8] & (1 << (idx % 8)) for idx in self._hashes(item))

    def __contains__(self, item: str) -> bool:
        return self.contains(item)

    def to_dict(self) -> dict:
        return {"capacity": self.capacity, "size_bits": self.size, "num_hashes": self.num_hashes,
                "set_bits": sum(bin(b).count("1") for b in self.bits)}


# ---------------- Consistent Hashing ----------------

class ConsistentHash:
    """一致性哈希：节点增删时最小迁移 / Minimal remapping on node changes."""

    def __init__(self, nodes: Sequence[str], replicas: int = 3) -> None:
        if replicas < 1:
            raise ValueError("replicas must be >= 1")
        self.replicas = replicas
        self.ring: Dict[int, str] = {}
        self._sorted_keys: List[int] = []
        for node in nodes:
            self.add_node(node)

    def _hash(self, text: str) -> int:
        return int.from_bytes(_sha256(text.encode("utf-8"))[:8], "big")

    def add_node(self, node: str) -> None:
        for i in range(self.replicas):
            key = self._hash(f"{node}#{i}")
            self.ring[key] = node
        self._sorted_keys = sorted(self.ring)

    def remove_node(self, node: str) -> None:
        for i in range(self.replicas):
            self.ring.pop(self._hash(f"{node}#{i}"), None)
        self._sorted_keys = sorted(self.ring)

    def get_node(self, key: str) -> str:
        """查 key 落到哪个节点 / Which node owns a key."""
        if not self.ring:
            raise ValueError("no nodes")
        h = self._hash(key)
        # bisect 找第一个 >= h 的环位置
        import bisect
        idx = bisect.bisect_left(self._sorted_keys, h)
        if idx == len(self._sorted_keys):
            idx = 0
        return self.ring[self._sorted_keys[idx]]

    def to_dict(self) -> dict:
        return {"nodes": sorted(set(self.ring.values())), "replicas": self.replicas, "ring_size": len(self.ring)}


# ---------------- HyperLogLog ----------------

class HyperLogLog:
    """HyperLogLog：大规模基数估计，确定性近似 / Cardinality estimation."""

    def __init__(self, precision: int = 12) -> None:
        if not 4 <= precision <= 16:
            raise ValueError("precision must be 4..16")
        self.precision = precision
        self.m = 1 << precision
        self.registers = bytearray(self.m)

    def _index_and_rank(self, item: str) -> Tuple[int, int]:
        digest = _sha256(item.encode("utf-8"))
        value = int.from_bytes(digest[:8], "big")
        index = value >> (64 - self.precision)
        rest = value & ((1 << (64 - self.precision)) - 1)
        rank = 1
        while rest and (rest & 1) == 0:
            rank += 1
            rest >>= 1
        if rest == 0:
            rank = 64 - self.precision + 1
        return index, rank

    def add(self, item: str) -> None:
        index, rank = self._index_and_rank(item)
        if rank > self.registers[index]:
            self.registers[index] = rank

    def count(self) -> int:
        """估计基数 / Estimate cardinality."""
        alpha = 0.7213 / (1 + 1.079 / self.m)
        harmonic = sum(2.0 ** -r for r in self.registers)
        estimate = alpha * self.m * self.m / harmonic
        # 小范围修正 / Small-range correction
        zeros = sum(1 for r in self.registers if r == 0)
        if zeros and estimate <= 2.5 * self.m:
            estimate = self.m * math.log(self.m / zeros)
        return int(round(estimate))

    def to_dict(self) -> dict:
        return {"precision": self.precision, "estimate": self.count()}
