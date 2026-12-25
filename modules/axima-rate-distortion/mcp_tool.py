"""axima-rate-distortion 的 MCP 工具 / MCP tools. handler 返回 JSON 字符串。"""

from __future__ import annotations

import json
from typing import Any

from rd import rate_distortion_curve, verify_codebook_bound


def _verify(args: dict) -> str:
    data = verify_codebook_bound(
        int(args.get("alphabet_size", 2)),
        int(args.get("source_dim", 3)),
        int(args.get("num_codewords", 2)),
        int(args.get("limit", 5000)),
    )
    return json.dumps(data, ensure_ascii=False)


def _curve(args: dict) -> str:
    lines = args.get("lines") or []
    budgets = args.get("budgets") or [2, 4]
    return json.dumps(rate_distortion_curve(lines, budgets), ensure_ascii=False)


def register(server: Any) -> None:
    from mcp import Tool

    server.register(Tool(
        "rd_bound_verify",
        "穷举小块码簿验证香农率失真下界（Hamming 失真）",
        {
            "type": "object",
            "properties": {
                "alphabet_size": {"type": "integer"},
                "source_dim": {"type": "integer"},
                "num_codewords": {"type": "integer"},
                "limit": {"type": "integer"},
            },
        },
        _verify,
    ))
    server.register(Tool(
        "rd_curve",
        "计算文本单元的经验率失真曲线（真实 zlib 码率 + 单元丢失率）",
        {
            "type": "object",
            "properties": {
                "lines": {"type": "array", "items": {"type": "string"}},
                "budgets": {"type": "array", "items": {"type": "integer"}},
            },
        },
        _curve,
    ))
