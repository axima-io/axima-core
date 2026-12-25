"""axima-surprisal-prune 的 MCP 工具 / MCP tools. handler 返回 JSON 字符串。"""

from __future__ import annotations

import json
from typing import Any

from surprisal import SurprisalPruner


def _prune(args: dict) -> str:
    text = args.get("text", "")
    ratio = float(args.get("keep_ratio", 0.5))
    query = args.get("query") or None
    corpus = args.get("corpus") or [text]
    pruner = SurprisalPruner().fit(corpus)
    return json.dumps(pruner.prune(text, keep_ratio=ratio, query=query), ensure_ascii=False)


def register(server: Any) -> None:
    from mcp import Tool

    server.register(Tool(
        "surprisal_prune",
        "零模型 surprisal 上下文修剪（保护数字/路径/标识符）",
        {
            "type": "object",
            "properties": {
                "text": {"type": "string"},
                "keep_ratio": {"type": "number"},
                "query": {"type": "string"},
                "corpus": {"type": "array", "items": {"type": "string"}},
            },
            "required": ["text"],
        },
        _prune,
    ))
