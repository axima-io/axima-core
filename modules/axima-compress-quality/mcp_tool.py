"""axima-compress-quality 的 MCP 工具 / MCP tools. handler 返回 JSON 字符串。"""

from __future__ import annotations

import json
from typing import Any

from quality import compare


def _compare(args: dict) -> str:
    corpus = args.get("lines") or []
    budget = int(args.get("budget", 3))
    return json.dumps(compare(corpus, budget), ensure_ascii=False)


def register(server: Any) -> None:
    from mcp import Tool

    server.register(Tool(
        "quality_compare",
        "真实对比 top-k 与贪心覆盖的保真度（数字由基准计算）",
        {
            "type": "object",
            "properties": {
                "lines": {"type": "array", "items": {"type": "string"}},
                "budget": {"type": "integer"},
            },
        },
        _compare,
    ))
