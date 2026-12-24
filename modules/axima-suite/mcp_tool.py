"""axima-suite 的 MCP 工具 / MCP tools. handler 返回 JSON 字符串。"""

from __future__ import annotations

import json
import os
from typing import Any

import suite


def _base_dir() -> str:
    try:
        here = os.path.dirname(os.path.abspath(__file__))
        return os.path.dirname(here)
    except NameError:
        return os.path.dirname(os.getcwd())


def _budgets(args: dict) -> list:
    b = args.get("budgets") or [2, 3, 4]
    return [int(x) for x in b]


def _run(args: dict) -> str:
    budgets = _budgets(args)
    run = suite.run_suite(_base_dir(), suite.DEFAULT_CORPUS, budgets)
    return json.dumps({
        "version": run.version, "corpus_fp": run.corpus_fp,
        "commitment": run.commitment, "verify": suite.verify(run),
        "modules": sorted(set(r.module for r in run.results)),
        "results": [r.to_dict() for r in run.results],
        "table": suite.compare_table(run),
    }, ensure_ascii=False)


def _verify(args: dict) -> str:
    budgets = _budgets(args)
    run = suite.run_suite(_base_dir(), suite.DEFAULT_CORPUS, budgets)
    return json.dumps({"verify": suite.verify(run), "commitment": run.commitment}, ensure_ascii=False)


def _reproduce(args: dict) -> str:
    budgets = _budgets(args)
    first = suite.run_suite(_base_dir(), suite.DEFAULT_CORPUS, budgets)
    second = suite.reproduce(first, _base_dir())
    return json.dumps({
        "first": first.commitment, "second": second.commitment,
        "reproducible": first.commitment == second.commitment and suite.verify(second),
    }, ensure_ascii=False)


def register(server: Any) -> None:
    from mcp import Tool

    schema = {
        "type": "object",
        "properties": {"budgets": {"type": "array", "items": {"type": "integer"}}},
    }
    server.register(Tool("suite_run", "端到端可复现基准：全压缩模块同语料评测 + hash 承诺", schema, _run))
    server.register(Tool("suite_verify", "复算并校验整轮基准承诺", schema, _verify))
    server.register(Tool("suite_reproduce", "重跑验证基准可复现", schema, _reproduce))
