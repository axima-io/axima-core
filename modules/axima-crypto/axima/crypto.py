"""系统密码学原语 / Cryptographic primitives (standard library).

承诺方案、Merkle 树与包含证明、Shamir 秘密共享、HMAC 消息认证。
基于 hashlib/hmac/secrets，用于教学与可验证性基础设施，非生产级密码库。
Commitments, Merkle trees/inclusion proofs, Shamir secret sharing, HMAC auth.
Built on hashlib/hmac/secrets; educational / verifiability infrastructure,
not a production-grade crypto library.

标准库实现，零重依赖 / Standard library only, no heavy deps.
"""

from __future__ import annotations

import hashlib
import secrets
from hmac import new as _hmac_new, compare_digest as _compare
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple


def sha256(data: Any) -> str:
    """对 bytes/str/可 JSON 序列化对象求 SHA-256 十六进制摘要。"""
    if isinstance(data, bytes):
        raw = data
    elif isinstance(data, str):
        raw = data.encode("utf-8")
    else:
        import json
        raw = json.dumps(data, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def hmac(key: Any, message: Any) -> str:
    """HMAC-SHA256 十六进制摘要。"""
    k = key.encode("utf-8") if isinstance(key, str) else (key if isinstance(key, bytes) else str(key).encode("utf-8"))
    m = message.encode("utf-8") if isinstance(message, str) else (message if isinstance(message, bytes) else str(message).encode("utf-8"))
    return _hmac_new(k, m, hashlib.sha256).hexdigest()


@dataclass
class Commitment:
    """哈希承诺：commit = H(value + nonce)，可揭示验证，隐藏原值。"""

    digest: str
    nonce: str

    @classmethod
    def create(cls, value: Any, nonce: Optional[str] = None) -> "Commitment":
        n = nonce or secrets.token_hex(16)
        return cls(digest=sha256(f"{n}:{sha256(value)}"), nonce=n)

    def verify(self, value: Any) -> bool:
        return _compare(self.digest, sha256(f"{self.nonce}:{sha256(value)}"))

    def to_dict(self) -> Dict[str, Any]:
        return {"digest": self.digest, "nonce": self.nonce}


@dataclass
class MerkleProof:
    """Merkle 包含证明：叶子值 + 各层兄弟哈希 + 位置位。"""

    leaf: str
    siblings: List[Tuple[str, str]]  # (sibling_hash, "L"|"R")

    def verify(self, root: str, hash_fn=sha256) -> bool:
        cur = self.leaf
        for sib, side in self.siblings:
            cur = hash_fn(sib + cur) if side == "L" else hash_fn(cur + sib)
        return _compare(cur, root)

    def to_dict(self) -> Dict[str, Any]:
        return {"leaf": self.leaf, "siblings": [list(s) for s in self.siblings]}


class MerkleTree:
    """Merkle 树，支持包含证明。叶子为原始字符串的 sha256。"""

    def __init__(self, items: List[Any], hash_fn=sha256) -> None:
        self.hash_fn = hash_fn
        self.leaves = [hash_fn(x) for x in items]
        self.levels: List[List[str]] = [self.leaves] if self.leaves else []
        while len(self.levels[-1]) > 1:
            cur = self.levels[-1]
            nxt = [hash_fn(cur[i] + (cur[i + 1] if i + 1 < len(cur) else cur[i]))
                   for i in range(0, len(cur), 2)]
            self.levels.append(nxt)

    @property
    def root(self) -> Optional[str]:
        return self.levels[-1][0] if self.levels else None

    def proof(self, index: int) -> MerkleProof:
        if not (0 <= index < len(self.leaves)):
            raise IndexError("leaf index out of range")
        siblings: List[Tuple[str, str]] = []
        idx = index
        for level in self.levels[:-1]:
            sib = idx ^ 1
            side = "L" if sib < idx else "R"
            sib_hash = level[sib] if sib < len(level) else level[idx]
            siblings.append((sib_hash, side))
            idx //= 2
        return MerkleProof(leaf=self.leaves[index], siblings=siblings)


def _eval_poly(coeffs: List[int], x: int, prime: int) -> int:
    acc = 0
    for c in reversed(coeffs):
        acc = (acc * x + c) % prime
    return acc


def split_secret(secret: int, threshold: int, shares: int, prime: int = 2**61 - 1) -> List[Tuple[int, int]]:
    """Shamir (threshold, shares) 秘密共享，返回 (x, y) 份额列表。"""
    if threshold < 2 or shares < threshold:
        raise ValueError("need 2 <= threshold <= shares")
    if not (0 <= secret < prime):
        raise ValueError("secret out of field")
    coeffs = [secret] + [secrets.randbelow(prime - 1) + 1 for _ in range(threshold - 1)]
    return [(x, _eval_poly(coeffs, x, prime)) for x in range(1, shares + 1)]


def combine_secret(points: List[Tuple[int, int]], prime: int = 2**61 - 1) -> int:
    """拉格朗日插值在 x=0 处恢复秘密（需 >= threshold 个不同份额）。"""
    if len(points) < 2:
        raise ValueError("need at least 2 points")
    xs = [x for x, _ in points]
    if len(set(xs)) != len(xs):
        raise ValueError("duplicate x in shares")
    result = 0
    for i, (xi, yi) in enumerate(points):
        num = den = 1
        for j, (xj, _) in enumerate(points):
            if i == j:
                continue
            num = (num * (-xj)) % prime
            den = (den * (xi - xj)) % prime
        inv = pow(den, prime - 2, prime)
        result = (result + yi * num % prime * inv) % prime
    return result


def sign(key: str, message: Any) -> str:
    """用 HMAC-SHA256 生成消息认证码（对称签名）。"""
    return hmac(key, message)


def verify_sig(key: str, message: Any, signature: str) -> bool:
    """常数时间验证消息认证码。"""
    return _compare(sign(key, message), signature)
