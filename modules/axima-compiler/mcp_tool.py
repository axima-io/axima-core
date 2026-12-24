"""axima-compiler 的 MCP 工具 / MCP tools. handler 返回 JSON 字符串。"""

from __future__ import annotations

import json
from typing import Any

from compiler import compile_and_run, compile_to_bytecode, parse, verify


def _run(args: dict) -> str:
    expr = args.get("expression", "1+2*3")
    env = args.get("env") or {}
    return json.dumps({
        "expression": expr,
        "result": compile_and_run(expr, env),
        "verified": verify(expr, env),
    }, ensure_ascii=False)


def _bytecode(args: dict) -> str:
    expr = args.get("expression", "1+2*3")
    code = compile_to_bytecode(parse(expr))
    return json.dumps({
        "expression": expr,
        "bytecode": [{"op": op, "arg": arg} for op, arg in code],
    }, ensure_ascii=False)


def register(server: Any) -> None:
    from mcp import Tool

    schema = {"type": "object", "properties": {
        "expression": {"type": "string"}, "env": {"type": "object"},
    }}
    server.register(Tool("compile_run", "编译并执行表达式（三重验证）", schema, _run))
    server.register(Tool("compile_bytecode", "查看表达式编译后的字节码", schema, _bytecode))
