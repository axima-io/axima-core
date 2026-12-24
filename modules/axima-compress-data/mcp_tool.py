"""axima-compress-data 的 MCP 工具 / MCP tools. handler 返回 JSON 字符串。"""

from __future__ import annotations

import json
from typing import Any

from data import compress_data, rebuild


def _compress(args: dict) -> str:
    data = args.get("data", {"id": 1, "name": "Axima", "meta": {"tags": ["a", "b"]}})
    budget = int(args.get("budget", 5))
    result = compress_data(data, budget)
    return json.dumps({
        "kept": [f.to_dict() for f in result.kept],
        "rebuilt": rebuild(result),
        "coverage": result.coverage,
    }, ensure_ascii=False)


def register(server: Any) -> None:
    from mcp import Tool

    server.register(Tool(
        "data_compress",
        "压缩结构化数据，重建时保持 dict/list 类型",
        {
            "type": "object",
            "properties": {
                "data": {"type": "object"},
                "budget": {"type": "integer"},
            },
        },
        _compress,
    ))
