"""axima-compiler 的 axima-cli 插件 / CLI plugin."""

from __future__ import annotations

import json
from typing import Any

from compiler import compile_and_run, compile_to_bytecode, eval_ast, parse, verify


def _cmd_run(args) -> int:
    extra = list(args.extra)
    expr = " ".join(extra) if extra else "1+2*3"
    ast = parse(expr)
    print(json.dumps({
        "expression": expr,
        "result": compile_and_run(expr),
        "ast": ast.to_dict(),
        "verified": verify(expr),
    }, ensure_ascii=False, indent=2))
    return 0


def _cmd_bytecode(args) -> int:
    extra = list(args.extra)
    expr = " ".join(extra) if extra else "1+2*3"
    code = compile_to_bytecode(parse(expr))
    print(json.dumps({
        "expression": expr,
        "bytecode": [{"op": op, "arg": arg} for op, arg in code],
    }, ensure_ascii=False, indent=2))
    return 0


class _Command:
    def __init__(self, name, description, handler, module):
        self.name = name
        self.description = description
        self.handler = handler
        self.module = module

    def to_dict(self):
        return {"name": self.name, "description": self.description, "module": self.module}


def register(cli: Any) -> None:
    cli.register(_Command("compile-run", "编译并执行表达式", _cmd_run, "axima-compiler"))
    cli.register(_Command("compile-bytecode", "查看表达式字节码", _cmd_bytecode, "axima-compiler"))
