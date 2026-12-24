"""axima-stream 的 MCP 工具 / MCP tools. handler 返回 JSON 字符串。"""

from __future__ import annotations

import json
from typing import Any

from stream import StreamCompressor


def _run(args: dict) -> str:
    lines = args.get("lines") or []
    capacity = int(args.get("capacity", 4))
    compressor = StreamCompressor(capacity=capacity)
    receipts = [compressor.feed(str(line)).to_dict() for line in lines]
    return json.dumps({
        "state": compressor.state.to_dict(),
        "receipts": receipts,
        "verify": compressor.verify(),
    }, ensure_ascii=False)


def register(server: Any) -> None:
    from mcp import Tool

    server.register(Tool(
        "stream_compress",
        "增量压缩文本行并输出可验证凭证链",
        {
            "type": "object",
            "properties": {
                "lines": {"type": "array", "items": {"type": "string"}},
                "capacity": {"type": "integer"},
            },
        },
        _run,
    ))
