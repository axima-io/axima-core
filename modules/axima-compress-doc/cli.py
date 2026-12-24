"""axima-compress-doc 的 axima-cli 插件 / CLI plugin."""

from __future__ import annotations

import json
import os
from typing import Any

from doc import compress_doc


def _sample_path() -> str:
    try:
        here = os.path.dirname(os.path.abspath(__file__))
    except NameError:
        here = os.path.join(os.path.dirname(os.getcwd()), "axima-compress-doc")
    return os.path.join(here, "sample.md")


def _cmd_outline(args) -> int:
    extra = list(args.extra)
    path = extra[0] if extra else _sample_path()
    with open(path, "r", encoding="utf-8") as handle:
        outline = compress_doc(handle.read())
    print(json.dumps(outline.to_dict(), ensure_ascii=False, indent=2))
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
    cli.register(_Command("doc-outline", "把 Markdown 压成大纲", _cmd_outline, "axima-compress-doc"))
