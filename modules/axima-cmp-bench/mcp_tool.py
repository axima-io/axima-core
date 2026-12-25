"""axima-cmp-bench 的 MCP 工具 / MCP tools. handler 返回 JSON 字符串。"""

from __future__ import annotations

import json
from typing import Any

from cmp_bench import run_benchmark


def _bench(args: dict) -> str:
    tasks = args.get("tasks") or []
    budgets = args.get("budgets") or [150, 300]
    strategy_names = args.get("strategies") or None
    report = run_benchmark(tasks, budgets=budgets, strategy_names=strategy_names)
    return json.dumps(report, ensure_ascii=False)


def register(server: Any) -> None:
    from mcp import Tool

    server.register(Tool(
        "cmp_bench",
        "运行多策略上下文压缩基准（solve_rate / token / 压缩次数 / 任务得失集合）",
        {
            "type": "object",
            "properties": {
                "tasks": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "name": {"type": "string"},
                            "steps": {"type": "array", "items": {"type": "string"}},
                            "needles": {"type": "array", "items": {"type": "string"}},
                        },
                    },
                },
                "budgets": {"type": "array", "items": {"type": "integer"}},
                "strategies": {"type": "array", "items": {"type": "string"}},
            },
            "required": ["tasks"],
        },
        _bench,
    ))
