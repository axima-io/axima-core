"""axima-compress 的 MCP 工具 / MCP tools. handler 返回 JSON 字符串。"""

from __future__ import annotations

import json
from typing import Any

from compress import compress_document, compress_code, compress_structured


def _compress(args: dict) -> str:
    text = args.get("text", "")
    budget = int(args.get("budget", 5))
    mode = args.get("mode", "document")
    if mode == "code":
        result = compress_code(text)
        return json.dumps({"symbols": result.symbols, "reduction": result.reduction}, ensure_ascii=False)
    if mode == "data":
        result = compress_structured({"data": text}, budget)
        return json.dumps({"kept": [f.path for f in result.kept], "coverage": result.coverage}, ensure_ascii=False)
    result = compress_document(text, budget)
    return json.dumps({
        "kept": result.kept_ids(), "coverage": result.coverage,
        "trace": result.trace.to_dict() if result.trace else None,
    }, ensure_ascii=False)


def register(server: Any) -> None:
    from mcp import Tool

    server.register(Tool(
        "compress_content",
        "用 FluxCompressor 压缩文本/代码/结构化数据",
        {"type": "object", "properties": {
            "text": {"type": "string"}, "budget": {"type": "integer"}, "mode": {"type": "string"},
        }},
        _compress,
    ))
