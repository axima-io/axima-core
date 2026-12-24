"""axima-diff 的 MCP 工具 / MCP tools. handler 返回 JSON 字符串。"""

from __future__ import annotations

import json
from typing import Any

from diff import apply, diff, make_patch, verify_patch


def _diff(args: dict) -> str:
    a = args.get("a", "Axima 可验证压缩\n零模型")
    b = args.get("b", "Axima 可验证压缩\n零模型\n零成本")
    patch = make_patch(a, b)
    return json.dumps({
        "ops": [o.to_dict() for o in patch.ops],
        "verified": verify_patch(patch, a, b),
        "restored": apply(a, patch.ops) == b,
        "commitment": patch.commitment,
    }, ensure_ascii=False)


def register(server: Any) -> None:
    from mcp import Tool

    server.register(Tool(
        "diff_patch",
        "Myers diff 两段文本并生成可验证 patch",
        {"type": "object", "properties": {"a": {"type": "string"}, "b": {"type": "string"}}},
        _diff,
    ))
