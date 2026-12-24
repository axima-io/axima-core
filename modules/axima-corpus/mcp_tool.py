"""axima-corpus 的 MCP 工具 / MCP tools. handler 返回 JSON 字符串。"""

from __future__ import annotations

import json
import os
from typing import Any

from corpus import Corpus, compare, evaluate


def _corpus_path() -> str:
    try:
        here = os.path.dirname(os.path.abspath(__file__))
    except NameError:
        here = os.path.join(os.path.dirname(os.getcwd()), "axima-corpus")
    return os.path.join(here, "corpus.json")


def _info(args: dict) -> str:
    corpus = Corpus.load(_corpus_path())
    return json.dumps(corpus.to_dict(), ensure_ascii=False)


def _evaluate(args: dict) -> str:
    corpus = Corpus.load(_corpus_path())
    budget = int(args.get("budget", 3))
    lines = args.get("lines") or []

    def compress_fn(texts, b):
        return sorted(texts, key=lambda t: -len(t))[:b]

    scores = evaluate(corpus, {"custom": compress_fn}, budget)
    return json.dumps([s.to_dict() for s in scores], ensure_ascii=False)


def register(server: Any) -> None:
    from mcp import Tool

    server.register(Tool(
        "corpus_info",
        "列出标准评测语料集与指纹",
        {"type": "object", "properties": {}},
        _info,
    ))
    server.register(Tool(
        "corpus_evaluate",
        "用统一语料评测压缩器（返回可比的保真度/压缩率）",
        {"type": "object", "properties": {"budget": {"type": "integer"}}},
        _evaluate,
    ))
