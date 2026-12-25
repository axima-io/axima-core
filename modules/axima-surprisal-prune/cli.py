"""axima-surprisal-prune 的 axima-cli 插件 / CLI plugin."""

from __future__ import annotations

import json
from typing import Any

from surprisal import SurprisalPruner

_DEFAULT_TEXT = (
    "The system status is normal and everything runs smoothly. "
    "Please read config/production.yaml and check timeout_ms=4500. "
    "The build hash is 9f8e7d6c5b4a. Everything remains completely fine."
)
_DEFAULT_CORPUS = [
    "The system status is normal and everything runs smoothly.",
    "Everything runs normally with normal operations.",
    "System status normal and completely smooth.",
    "config/production.yaml contains timeout_ms settings.",
]


def _cmd_prune(args) -> int:
    extra = list(args.extra)
    ratio = 0.5
    texts = extra
    if extra and extra[0].endswith(".json") is False:
        try:
            ratio = float(extra[0])
            texts = extra[1:]
        except ValueError:
            ratio = 0.5
    text = " ".join(texts) if texts else _DEFAULT_TEXT
    pruner = SurprisalPruner().fit(_DEFAULT_CORPUS + [text])
    result = pruner.prune(text, keep_ratio=ratio)
    print(json.dumps(result, ensure_ascii=False, indent=2))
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
        "surprisal-prune",
        "按 surprisal 修剪上下文并保护数字/路径/标识符（参数 [keep_ratio] [text...]）",
        _cmd_prune,
        "axima-surprisal-prune",
    ))
