"""axima-compress-doc 的 MCP 工具 / MCP tools. handler 返回 JSON 字符串。"""

from __future__ import annotations

import json
import os
from typing import Any

from doc import compress_doc


def _sample_path() -> str:
    try:
        here = os.path.dirname(os.path.abspath(__file__))
    except NameError:
        here = os.path.join(os.path.dirname(os.getcwd()), "axima-compress-doc")
    return os.path.join(here, "sample.md")


def _outline(args: dict) -> str:
    text = args.get("text")
    if text is None:
        with open(_sample_path(), "r", encoding="utf-8") as handle:
            text = handle.read()
    return json.dumps(compress_doc(text).to_dict(), ensure_ascii=False)


def register(server: Any) -> None:
    from mcp import Tool

    server.register(Tool(
        "doc_outline",
        "把 Markdown 压成大纲（保留标题层级/列表/代码语言，丢弃正文）",
        {"type": "object", "properties": {"text": {"type": "string"}}},
        _outline,
    ))
