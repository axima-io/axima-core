"""axima-hierarchical 的 axima-cli 插件 / CLI plugin."""

from __future__ import annotations

import json
import os
from typing import Any

from hierarchical import build_levels, progressive


def _sample_path() -> str:
    try:
        here = os.path.dirname(os.path.abspath(__file__))
    except NameError:
        here = os.path.join(os.path.dirname(os.getcwd()), "axima-hierarchical")
    return os.path.join(here, "sample.txt")


def _cmd_view(args) -> int:
    extra = list(args.extra)
    budget = int(extra[0]) if extra and extra[0].isdigit() else 5
    with open(_sample_path(), "r", encoding="utf-8") as handle:
        units = build_levels(handle.read())
    views = progressive(units, [1, 2, 4, 6, 8])
    chosen = min(views, key=lambda v: abs(v.budget - budget))
    print(json.dumps(chosen.to_dict(), ensure_ascii=False, indent=2))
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
    cli.register(_Command("hier-view", "按预算展开分层视图", _cmd_view, "axima-hierarchical"))
