"""增量差分协议 / Incremental diff protocol.

纯标准库实现 Myers diff（最少编辑脚本）+ 可验证 patch：
- diff(a, b) 返回最小操作序列（keep/delete/insert）
- apply(a, ops) 从 a 还原出 b
- make_patch / verify_patch 用 hash 承诺绑定 patch，防篡改

Myers diff + verifiable patches. Standard library only.
"""

from __future__ import annotations

import hashlib
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Sequence, Tuple


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


@dataclass
class Op:
    """一个编辑操作 / One edit operation."""
    kind: str  # keep / delete / insert
    value: str

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class Patch:
    """可验证 patch / Verifiable patch."""
    base_hash: str
    target_hash: str
    ops: List[Op]
    commitment: str = ""

    def to_dict(self) -> dict:
        return {
            "base_hash": self.base_hash,
            "target_hash": self.target_hash,
            "ops": [o.to_dict() for o in self.ops],
            "commitment": self.commitment,
        }


def _lines(text: str) -> List[str]:
    return text.splitlines()


def diff(a: str, b: str) -> List[Op]:
    """Myers diff：最少编辑脚本 / Minimum edit script.

    用标准 Myers 算法（D 递增，贪心扩展 snake）求最短编辑路径。
    """
    a_lines, b_lines = _lines(a), _lines(b)
    n, m = len(a_lines), len(b_lines)
    max_d = n + m
    # V[k] = 当前 d 下，x 的最大值
    V: Dict[int, int] = {1: 0}
    trace: List[Dict[int, int]] = []
    for d in range(max_d + 1):
        trace.append(dict(V))
        for k in range(-d, d + 1, 2):
            if k == -d or (k != d and V.get(k - 1, -1) < V.get(k + 1, -1)):
                x = V.get(k + 1, 0)
            else:
                x = V.get(k - 1, 0) + 1
            y = x - k
            while x < n and y < m and a_lines[x] == b_lines[y]:
                x += 1
                y += 1
            V[k] = x
            if x >= n and y >= m:
                return _backtrack(trace, a_lines, b_lines, d)
    return []


def _backtrack(trace: List[Dict[int, int]], a: List[str], b: List[str], d: int) -> List[Op]:
    """从 trace 回溯构造操作序列 / Backtrack to build ops."""
    x, y = len(a), len(b)
    ops: List[Op] = []
    for depth in range(d, -1, -1):
        V = trace[depth]
        k = x - y
        if k == -depth or (k != depth and V.get(k - 1, -1) < V.get(k + 1, -1)):
            prev_k = k + 1
        else:
            prev_k = k - 1
        prev_x = V.get(prev_k, 0)
        prev_y = prev_x - prev_k
        while x > prev_x and y > prev_y:
            ops.append(Op("keep", a[x - 1]))
            x -= 1
            y -= 1
        if depth > 0:
            if x == prev_x:
                ops.append(Op("insert", b[y - 1]))
                y -= 1
            else:
                ops.append(Op("delete", a[x - 1]))
                x -= 1
    ops.reverse()
    return ops


def apply(a: str, ops: Sequence[Op]) -> str:
    """把 ops 应用到 a 得到 b / Apply ops to a to get b."""
    result: List[str] = []
    for op in ops:
        if op.kind in ("keep", "insert"):
            result.append(op.value)
        # delete 跳过
    return "\n".join(result)


def _patch_commitment(base_hash: str, target_hash: str, ops: Sequence[Op]) -> str:
    return _sha256(_canonical({
        "base": base_hash,
        "target": target_hash,
        "ops": [o.to_dict() for o in ops],
    }))


def _canonical(obj: Any) -> str:
    import json
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def make_patch(a: str, b: str) -> Patch:
    """生成可验证 patch / Create a verifiable patch."""
    ops = diff(a, b)
    patch = Patch(_sha256(a), _sha256(b), ops)
    patch.commitment = _patch_commitment(patch.base_hash, patch.target_hash, ops)
    return patch


def verify_patch(patch: Patch, a: str, b: str) -> bool:
    """验证 patch 完整且正确 / Verify patch integrity and correctness."""
    if patch.base_hash != _sha256(a):
        return False
    if patch.target_hash != _sha256(b):
        return False
    if patch.commitment != _patch_commitment(patch.base_hash, patch.target_hash, patch.ops):
        return False
    return apply(a, patch.ops) == b


def verify_patch_integrity(patch: Patch) -> bool:
    """仅验证承诺（不需原文）/ Verify commitment only (no source needed)."""
    return patch.commitment == _patch_commitment(patch.base_hash, patch.target_hash, patch.ops)
