"""axima-linalg 的 MCP 工具 / MCP tools. handler 返回 JSON 字符串。"""

from __future__ import annotations

import json
from typing import Any

from linalg import cosine, dot, matmul, tfidf_vectors, similarity_matrix


def _cosine(args: dict) -> str:
    a = args.get("a", [1, 2, 3])
    b = args.get("b", [1, 2, 3])
    return json.dumps({"a": a, "b": b, "cosine": round(cosine(a, b), 6)}, ensure_ascii=False)


def _tfidf(args: dict) -> str:
    corpus = args.get("corpus") or ["Axima 可验证压缩", "可验证压缩引擎", "完全不相关的内容"]
    def cjk(text):
        return [ch for ch in str(text) if ch.strip()]
    vectors, vocab = tfidf_vectors(corpus, tokenizer=cjk)
    sim = similarity_matrix(vectors)
    return json.dumps({
        "vocab_size": len(vocab),
        "similarity_matrix": [[round(x, 6) for x in row] for row in sim],
    }, ensure_ascii=False)


def register(server: Any) -> None:
    from mcp import Tool

    server.register(Tool("linalg_cosine", "计算余弦相似度",
        {"type": "object", "properties": {"a": {"type": "array"}, "b": {"type": "array"}}}, _cosine))
    server.register(Tool("linalg_tfidf", "TF-IDF 相似度矩阵",
        {"type": "object", "properties": {"corpus": {"type": "array"}}}, _tfidf))
