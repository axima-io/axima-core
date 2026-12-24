"""axima-compress-code 的 MCP 工具 / MCP tools for axima-compress-code.

handler 返回 JSON 字符串（axima-mcp 用 str(result) 包装）。
"""

from __future__ import annotations

import json
import os
from typing import Any

from code import compress_code


def _sample_path() -> str:
    try:
        here = os.path.dirname(os.path.abspath(__file__))
    except NameError:
        here = os.path.join(os.path.dirname(os.getcwd()), "axima-compress-code")
    return os.path.join(here, "sample.py")


def _skeleton(args: dict) -> str:
    text = args.get("source")
    if text is None:
        with open(_sample_path(), "r", encoding="utf-8") as handle:
            text = handle.read()
    skeleton = compress_code(text)
    return json.dumps(skeleton.to_dict(), ensure_ascii=False)


def register(server: Any) -> None:
    from mcp import Tool

    server.register(Tool(
        "code_skeleton",
        "把源码压成符号骨架（保留 import/签名/docstring，函数体用 ...）",
        {"type": "object", "properties": {"source": {"type": "string"}}},
        _skeleton,
    ))
