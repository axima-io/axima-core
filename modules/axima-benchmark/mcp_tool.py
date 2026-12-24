"""axima-benchmark 的 MCP 工具 / MCP tools. handler 返回 JSON 字符串。"""

from __future__ import annotations

import json
from typing import Any

from benchmark import Corpus, measure


def _measure(args: dict) -> str:
    lines = args.get("lines") or []
    budget = int(args.get("budget", 5))
    corpus = Corpus("custom", lines)
    def topk(texts, b):
        return sorted(texts, key=lambda t: -len(t))[:b]
    result = measure(corpus, topk, budget, algorithm="top-k")
    return json.dumps(result.to_dict(), ensure_ascii=False)


def register(server: Any) -> None:
    from mcp import Tool

    server.register(Tool(
        "bench_measure",
        "用提供语料测量保真率（独立计算，不接受自报数字）",
        {"type": "object", "properties": {
            "lines": {"type": "array"}, "budget": {"type": "integer"},
        }},
        _measure,
    ))
