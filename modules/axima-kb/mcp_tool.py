"""axima-kb 的 MCP 工具 / MCP tools. handler 返回 JSON 字符串。"""

from __future__ import annotations

import json
from typing import Any

from kb import KnowledgeGraph, extract_relations


def _build(args: dict) -> str:
    lines = args.get("lines") or []
    graph = KnowledgeGraph()
    for line in lines:
        graph.ingest(str(line))
    return json.dumps(graph.to_dict(), ensure_ascii=False)


def _query(args: dict) -> str:
    lines = args.get("lines") or []
    graph = KnowledgeGraph()
    for line in lines:
        graph.ingest(str(line))
    subject = args.get("subject")
    results = graph.query(subject=subject)
    return json.dumps([t.to_dict() for t in results], ensure_ascii=False)


def register(server: Any) -> None:
    from mcp import Tool

    server.register(Tool(
        "kb_build",
        "从文本行抽取三元组构建知识图谱",
        {"type": "object", "properties": {"lines": {"type": "array", "items": {"type": "string"}}}},
        _build,
    ))
    server.register(Tool(
        "kb_query",
        "按主语查询知识图谱三元组",
        {"type": "object", "properties": {
            "lines": {"type": "array", "items": {"type": "string"}},
            "subject": {"type": "string"},
        }},
        _query,
    ))
