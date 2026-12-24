"""axima-corpus 的 axima-cli 插件 / CLI plugin."""

from __future__ import annotations

import json
import os
from typing import Any

from corpus import Corpus, compare, evaluate


def _corpus_path() -> str:
    try:
        here = os.path.dirname(os.path.abspath(__file__))
    except NameError:
        here = os.path.join(os.path.dirname(os.getcwd()), "axima-corpus")
    return os.path.join(here, "corpus.json")


def _topk(texts, budget):
    return sorted(texts, key=lambda t: -len(t))[:budget]


def _cmd_info(args) -> int:
    print(json.dumps(_load().to_dict(), ensure_ascii=False, indent=2))
    return 0


def _cmd_eval(args) -> int:
    extra = list(args.extra)
    budget = int(extra[0]) if extra and extra[0].isdigit() else 3
    scores = evaluate(_load(), {"topk": _topk}, budget)
    print(json.dumps([s.to_dict() for s in scores], ensure_ascii=False, indent=2))
    return 0


def _load() -> Corpus:
    return Corpus.load(_corpus_path())


class _Command:
    def __init__(self, name, description, handler, module):
        self.name = name
        self.description = description
        self.handler = handler
        self.module = module

    def to_dict(self):
        return {"name": self.name, "description": self.description, "module": self.module}


def register(cli: Any) -> None:
    cli.register(_Command("corpus-info", "列出标准语料集与指纹", _cmd_info, "axima-corpus"))
    cli.register(_Command("corpus-eval", "用统一语料评测压缩器", _cmd_eval, "axima-corpus"))
