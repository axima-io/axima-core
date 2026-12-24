"""axima-info 的 MCP 工具 / MCP tools. handler 返回 JSON 字符串。"""

from __future__ import annotations

import json
from typing import Any

from info import entropy, kl_divergence, mutual_information


def _entropy(args: dict) -> str:
    items = args.get("items") or []
    return json.dumps({"items": len(items), "entropy_bits": round(entropy(items), 6)}, ensure_ascii=False)


def _mi(args: dict) -> str:
    pairs = [tuple(p) for p in (args.get("pairs") or [])]
    return json.dumps({
        "pairs": len(pairs),
        "H_X": round(entropy([p[0] for p in pairs]), 6),
        "H_Y": round(entropy([p[1] for p in pairs]), 6),
        "I_XY": round(mutual_information(pairs), 6),
    }, ensure_ascii=False)


def _kl(args: dict) -> str:
    p = args.get("p") or []
    q = args.get("q") or []
    return json.dumps({"kl_bits": round(kl_divergence(p, q), 6)}, ensure_ascii=False)


def register(server: Any) -> None:
    from mcp import Tool

    server.register(Tool("info_entropy", "计算香农熵", {"type": "object", "properties": {"items": {"type": "array"}}}, _entropy))
    server.register(Tool("info_mi", "计算互信息", {"type": "object", "properties": {"pairs": {"type": "array"}}}, _mi))
    server.register(Tool("info_kl", "计算 KL 散度", {"type": "object", "properties": {"p": {"type": "array"}, "q": {"type": "array"}}}, _kl))
