"""axima-cmp-bench 的 axima-cli 插件 / CLI plugin."""

from __future__ import annotations

import json
import os
from typing import Any

from cmp_bench import format_report, run_benchmark

try:
    _HERE = os.path.dirname(os.path.abspath(__file__))
except NameError:
    _HERE = os.getcwd()


def _cmd_bench(args) -> int:
    extra = list(args.extra)
    path = os.path.join(_HERE, "benchmark_tasks.json")
    budgets = [150, 300]
    if extra:
        with open(extra[0], "r", encoding="utf-8") as f:
            tasks = json.load(f)
        if len(extra) > 1:
            budgets = [int(x) for x in extra[1:]]
    else:
        with open(path, "r", encoding="utf-8") as f:
            tasks = json.load(f)
    report = run_benchmark(tasks, budgets=budgets)
    print(json.dumps(report, ensure_ascii=False, indent=2))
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
    cli.register(_Command(
        "cmp-bench",
        "多策略上下文压缩基准（参数 [tasks.json] [budget1 budget2...]）",
        _cmd_bench,
        "axima-cmp-bench",
    ))
