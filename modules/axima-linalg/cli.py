"""axima-linalg 的 axima-cli 插件 / CLI plugin."""

from __future__ import annotations

import json
from typing import Any

from linalg import cosine, dot, tfidf_vectors, similarity_matrix


def _cmd_cosine(args) -> int:
    extra = list(args.extra)
    a = [float(x) for x in extra[0].split(",")] if extra else [1, 2, 3]
    b = [float(x) for x in extra[1].split(",")] if len(extra) > 1 else [1, 2, 3]
    print(json.dumps({"a": a, "b": b, "cosine": round(cosine(a, b), 6)}, ensure_ascii=False))
    return 0


def _cmd_tfidf(args) -> int:
    corpus = ["Axima 可验证压缩", "可验证压缩引擎", "完全不相关的内容"]
    def cjk(text):
        return [ch for ch in text if ch.strip()]
    vectors, vocab = tfidf_vectors(corpus, tokenizer=cjk)
    sim = similarity_matrix(vectors)
    print(json.dumps({
        "corpus": corpus,
        "vocab_size": len(vocab),
        "similarity_matrix": [[round(x, 3) for x in row] for row in sim],
    }, ensure_ascii=False, indent=2))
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
    cli.register(_Command("linalg-cosine", "计算两向量余弦相似度", _cmd_cosine, "axima-linalg"))
    cli.register(_Command("linalg-tfidf", "对真实语料做 TF-IDF 相似度", _cmd_tfidf, "axima-linalg"))
