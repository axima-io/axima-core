"""虚拟文件系统与可验证归档 / Virtual filesystem & verifiable archive.

内容寻址 inode、目录树、打包/解包、Merkle 根哈希验证完整性。
纯标准库，用于教学与可验证打包，非真实 OS 文件系统。
Content-addressed inodes, directory tree, pack/unpack, Merkle root for
integrity. Standard library only; educational / verifiable archive.

标准库实现，零重依赖 / Standard library only, no heavy deps.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from typing import Any, Dict, List


def _hash(data) -> str:
    if isinstance(data, str):
        data = data.encode('utf-8')
    return hashlib.sha256(data).hexdigest()


@dataclass
class Inode:
    """内容寻址文件节点 / Content-addressed file inode."""

    name: str
    content: bytes
    digest: str = ""

    def __post_init__(self) -> None:
        if not self.digest:
            self.digest = _hash(self.content)

    def to_dict(self) -> Dict[str, Any]:
        return {"name": self.name, "digest": self.digest,
                "content": self.content.decode("utf-8", "replace"), "size": len(self.content)}


class VirtualFS:
    """扁平/路径虚拟文件系统 / Path-based virtual filesystem."""

    def __init__(self) -> None:
        self._files: Dict[str, Inode] = {}

    def write(self, path: str, content: bytes) -> Inode:
        """写入文件 / Write a file."""
        norm = "/" + path.strip("/")
        inode = Inode(norm, content)
        self._files[norm] = inode
        return inode

    def read(self, path: str) -> bytes:
        norm = "/" + path.strip("/")
        if norm not in self._files:
            raise FileNotFoundError(norm)
        return self._files[norm].content

    def exists(self, path: str) -> bool:
        return ("/" + path.strip("/")) in self._files

    def ls(self, prefix: str = "/") -> List[str]:
        p = "/" + prefix.strip("/")
        if p == "/":
            return sorted(self._files)
        return sorted(k for k in self._files if k.startswith(p.rstrip("/") + "/"))

    def remove(self, path: str) -> None:
        norm = "/" + path.strip("/")
        self._files.pop(norm, None)

    def to_dict(self) -> Dict[str, Any]:
        return {"files": {k: v.to_dict() for k, v in sorted(self._files.items())},
                "root": root_hash(self)}

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "VirtualFS":
        fs = cls()
        for path, info in data.get("files", {}).items():
            fs.write(path, info["content"].encode("utf-8"))
        return fs


def root_hash(fs: VirtualFS) -> str:
    """整棵文件系统 Merkle 根（按路径排序，确定性）。

    Merkle root over sorted (path, content_digest) pairs — deterministic.
    """
    leaves = [_hash(f"{p}:{fs._files[p].digest}".encode("utf-8")) for p in sorted(fs._files)]
    if not leaves:
        return _hash(b"")
    while len(leaves) > 1:
        leaves = [_hash(leaves[i] + (leaves[i + 1] if i + 1 < len(leaves) else leaves[i]))
                  for i in range(0, len(leaves), 2)]
    return leaves[0]


def pack(fs: VirtualFS) -> str:
    """打包为可验证 JSON 文本 / Pack to verifiable JSON text."""
    return json.dumps(fs.to_dict(), ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def unpack(blob: str, verify: bool = True) -> VirtualFS:
    """解包；verify=True 时校验 Merkle 根 / Unpack, optionally verify root."""
    data = json.loads(blob)
    fs = VirtualFS.from_dict(data)
    if verify and data.get("root") != root_hash(fs):
        raise ValueError("archive root hash mismatch (tampered)")
    return fs
