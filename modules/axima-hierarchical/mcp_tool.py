"""axima-hierarchical 的 MCP 工具 / MCP tools. handler 返回 JSON 字符串。"""

from __future__ import annotations

import json
from typing import Any

from hierarchical import build_levels, compress_at_level, verify_progressive


def _view(args: dict) -> str:
    text = args.get("text", "")
    budget = int(args.get("budget", 4))
    units = build_levels(text)
    view = compress_at_level(units, budget)
    return json.dumps(view.to_dict(), ensure_ascii=False)


def _progressive(args: dict) -> str:
    text = args.get("text", "")
    budgets = args.get("budgets", [1, 2, 4, 6])
    units = build_levels(text)
    views = [compress_at_level(units, b) for b in budgets]
    return json.dumps({"views": [v.to_dict() for v in views], "monotonic": verify_progressive(views)}, ensure_ascii=False)


def register(server: Any) -> None:
    from mcp import Tool

    server.register(Tool(
        "hier_view",
        "按预算展开分层压缩视图（骨架→要点→细节）",
        {"type": "object", "properties": {
            "text": {"type": "string"},
            "budget": {"type": "integer"},
        }},
        _view,
    ))
    server.register(Tool(
        "hier_progressive",
        "返回多个预算的渐进视图并验证单调包含",
        {"type": "object", "properties": {
            "text": {"type": "string"},
            "budgets": {"type": "array", "items": {"type": "integer"}},
        }},
        _progressive,
    ))
