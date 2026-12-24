"""axima-kb 的 axima-cli 插件 / CLI plugin."""

from __future__ import annotations

import json
import os
from typing import Any

from kb import KnowledgeGraph


def _sample_path() -> str:
    try:
        here = os.path.dirname(os.path.abspath(__file__))
    except NameError:
        here = os.path.join(os.path.dirname(os.getcwd()), "axima-kb")
    return os.path.join(here, "sample.txt")


def _graph() -> KnowledgeGraph:
    graph = KnowledgeGraph()
    with open(_sample_path(), "r", encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                graph.ingest(line.strip())
    return graph


def _cmd_build(args) -> int:
    print(json.dumps(_graph().to_dict(), ensure_ascii=False, indent=2))
    return 0


def _cmd_query(args) -> int:
    extra = list(args.extra)
    subject = extra[0] if extra else None
    results = _graph().query(subject=subject)
    print(json.dumps([t.to_dict() for t in results], ensure_ascii=False, indent=2))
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
    cli.register(_Command("kb-build", "从真实语料构建知识图谱", _cmd_build, "axima-kb"))
    cli.register(_Command("kb-query", "按主语查询三元组", _cmd_query, "axima-kb"))
