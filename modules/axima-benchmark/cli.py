"""axima-benchmark 的 axima-cli 插件 / CLI plugin."""

from __future__ import annotations

import json
import os
from typing import Any

from benchmark import Corpus, measure


def _sample_path() -> str:
    try:
        here = os.path.dirname(os.path.abspath(__file__))
    except NameError:
        here = os.path.join(os.path.dirname(os.getcwd()), "axima-benchmark")
    return os.path.join(here, "corpus.txt")


def _topk(texts, budget):
    return sorted(texts, key=lambda t: -len(t))[:budget]


def _cmd_measure(args) -> int:
    extra = list(args.extra)
    budget = int(extra[0]) if extra and extra[0].isdigit() else 5
    corpus = Corpus.from_file("benchmark corpus", _sample_path())
    result = measure(corpus, _topk, budget, algorithm="top-k")
    print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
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
    cli.register(_Command("bench-measure", "用固定语料测量压缩保真率", _cmd_measure, "axima-benchmark"))
