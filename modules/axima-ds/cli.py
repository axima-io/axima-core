"""axima-ds 的 axima-cli 插件 / CLI plugin."""

from __future__ import annotations

import json
from typing import Any

from ds import BloomFilter, ConsistentHash, HyperLogLog, MerkleTree


def _cmd_merkle(args) -> int:
    extra = list(args.extra) or ["Axima", "CJK", "RAG", "Flux"]
    tree = MerkleTree([x.encode() for x in extra])
    proof = tree.proof(0)
    print(json.dumps({**tree.to_dict(), "proof0": proof.to_dict(), "verified": MerkleTree.verify(proof)}, ensure_ascii=False, indent=2))
    return 0


def _cmd_bloom(args) -> int:
    bf = BloomFilter(100)
    for item in ["axima", "cjk", "rag"]:
        bf.add(item)
    print(json.dumps({**bf.to_dict(), "has_axima": "axima" in bf, "has_ghost": "ghost" in bf}, ensure_ascii=False, indent=2))
    return 0


class _Command:
    def __init__(self, name, description, handler, module):
        self.name = name
        self.description = description
        self.handler = handler
        self.module = module

    def to_dict(self):
        return {"name": self.name, "description": self.description, "module": self.module}


def register(cli: Any) -> None:
    cli.register(_Command("ds-merkle", "构建 Merkle 树并生成包含证明", _cmd_merkle, "axima-ds"))
    cli.register(_Command("ds-bloom", "演示 Bloom Filter 成员查询", _cmd_bloom, "axima-ds"))
