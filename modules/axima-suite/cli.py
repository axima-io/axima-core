"""axima-suite 的 axima-cli 插件 / CLI plugin."""

from __future__ import annotations

import json
import os
from typing import Any

import suite


def _base_dir() -> str:
    """兄弟仓库所在目录；兼容 discover() 用 exec 加载（无 __file__）。"""
    try:
        here = os.path.dirname(os.path.abspath(__file__))
        return os.path.dirname(here)
    except NameError:
        return os.path.dirname(os.getcwd())


def _budgets(extra) -> list:
    return [int(x) for x in extra] if extra else [2, 3, 4]


def _cmd_run(args) -> int:
    budgets = _budgets(list(args.extra))
    run = suite.run_suite(_base_dir(), suite.DEFAULT_CORPUS, budgets)
    print(json.dumps({
        "version": run.version,
        "corpus_fp": run.corpus_fp,
        "commitment": run.commitment,
        "verify": suite.verify(run),
        "modules": sorted(set(r.module for r in run.results)),
        "results": [r.to_dict() for r in run.results],
        "table": suite.compare_table(run),
    }, ensure_ascii=False, indent=2))
    return 0


def _cmd_verify(args) -> int:
    budgets = _budgets(list(args.extra))
    run = suite.run_suite(_base_dir(), suite.DEFAULT_CORPUS, budgets)
    ok = suite.verify(run)
    print(json.dumps({"verify": ok, "commitment": run.commitment}, ensure_ascii=False))
    return 0 if ok else 1


def _cmd_reproduce(args) -> int:
    budgets = _budgets(list(args.extra))
    first = suite.run_suite(_base_dir(), suite.DEFAULT_CORPUS, budgets)
    second = suite.reproduce(first, _base_dir())
    ok = first.commitment == second.commitment and suite.verify(second)
    print(json.dumps({
        "first": first.commitment, "second": second.commitment,
        "reproducible": ok,
    }, ensure_ascii=False, indent=2))
    return 0 if ok else 1


class _Command:
    def __init__(self, name, description, handler, module):
        self.name = name
        self.description = description
        self.handler = handler
        self.module = module

    def to_dict(self):
        return {"name": self.name, "description": self.description, "module": self.module}


def register(cli: Any) -> None:
    cli.register(_Command("suite-run", "端到端可复现基准：全压缩模块同语料评测 + hash 承诺", _cmd_run, "axima-suite"))
    cli.register(_Command("suite-verify", "复算并校验整轮基准承诺", _cmd_verify, "axima-suite"))
    cli.register(_Command("suite-reproduce", "重跑验证基准可复现（承诺一致）", _cmd_reproduce, "axima-suite"))
