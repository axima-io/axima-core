"""axima-standard 的 MCP 工具 / MCP tools. handler 返回 JSON 字符串。"""

from __future__ import annotations

import json
from typing import Any

from standard import ScoreSpec, issue_certificate


def _grade(args: dict) -> str:
    coverage = float(args.get("coverage", 0.8))
    return json.dumps({"coverage": coverage, "grade": ScoreSpec().grade(coverage)}, ensure_ascii=False)


def _cert(args: dict) -> str:
    class R:
        coverage = float(args.get("coverage", 0.8))
    return json.dumps(issue_certificate(R()).to_dict(), ensure_ascii=False)


def register(server: Any) -> None:
    from mcp import Tool

    schema = {"type": "object", "properties": {"coverage": {"type": "number"}}}
    server.register(Tool("std_grade", "按评分规范评级", schema, _grade))
    server.register(Tool("std_cert", "颁发合规证书", schema, _cert))
