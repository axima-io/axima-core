"""axima-ds 的 MCP 工具 / MCP tools. handler 返回 JSON 字符串。"""

from __future__ import annotations

import json
from typing import Any

from ds import BloomFilter, ConsistentHash, HyperLogLog, MerkleTree


def _merkle(args: dict) -> str:
    items = args.get("items") or ["Axima", "CJK", "RAG"]
    tree = MerkleTree([str(x).encode() for x in items])
    idx = int(args.get("index", 0)) % len(items)
    proof = tree.proof(idx)
    return json.dumps({**tree.to_dict(), "proof": proof.to_dict(), "verified": MerkleTree.verify(proof)}, ensure_ascii=False)


def _bloom(args: dict) -> str:
    items = args.get("items") or ["axima", "cjk", "rag"]
    bf = BloomFilter(100)
    for item in items:
        bf.add(str(item))
    query = args.get("query", "")
    return json.dumps({**bf.to_dict(), "query": query, "contains": bf.contains(query)}, ensure_ascii=False)


def _hash(args: dict) -> str:
    nodes = args.get("nodes") or ["n1", "n2", "n3"]
    ch = ConsistentHash(nodes)
    key = args.get("key", "key1")
    return json.dumps({**ch.to_dict(), "key": key, "node": ch.get_node(key)}, ensure_ascii=False)


def register(server: Any) -> None:
    from mcp import Tool

    server.register(Tool("ds_merkle", "构建 Merkle 树并生成可验证包含证明",
        {"type": "object", "properties": {"items": {"type": "array"}, "index": {"type": "integer"}}}, _merkle))
    server.register(Tool("ds_bloom", "Bloom Filter 成员查询（无假阴性）",
        {"type": "object", "properties": {"items": {"type": "array"}, "query": {"type": "string"}}}, _bloom))
    server.register(Tool("ds_hash", "一致性哈希定位节点",
        {"type": "object", "properties": {"nodes": {"type": "array"}, "key": {"type": "string"}}}, _hash))
