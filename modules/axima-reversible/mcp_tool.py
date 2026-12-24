"""axima-reversible 的 MCP 工具 / MCP tools. handler 返回 JSON 字符串。"""

from __future__ import annotations

import json
from typing import Any

from reversible import encode, decode, verify_roundtrip


def _encode(args: dict) -> str:
    text = args.get("text", "")
    packed = encode(text)
    return json.dumps({**packed.to_dict(), "roundtrip_ok": decode(packed) == text}, ensure_ascii=False)


def _roundtrip(args: dict) -> str:
    text = args.get("text", "")
    packed = encode(text)
    return json.dumps({"ok": decode(packed) == text, "ratio": packed.ratio}, ensure_ascii=False)


def register(server: Any) -> None:
    from mcp import Tool

    schema = {"type": "object", "properties": {"text": {"type": "string"}}}
    server.register(Tool("rev_encode", "无损编码文本并报告压缩率", schema, _encode))
    server.register(Tool("rev_roundtrip", "验证文本 100% 无损还原", schema, _roundtrip))
