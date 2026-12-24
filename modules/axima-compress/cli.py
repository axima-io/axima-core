"""axima-compress 的 axima-cli 插件 / CLI plugin.

参数用位置形式（args.extra），不依赖 __file__ / from cli import Command，
兼容 discover() 用 exec 加载。
"""

from __future__ import annotations

import json
import os
from typing import Any

from compress import FluxCompressor, compress_code, compress_document, compress_structured


def _sample_path() -> str:
    try:
        here = os.path.dirname(os.path.abspath(__file__))
    except NameError:
        here = os.path.join(os.path.dirname(os.getcwd()), "axima-compress")
    return os.path.join(here, "README.md")


def _cmd_compress(args) -> int:
    extra = list(args.extra)
    budget = int(extra[0]) if extra and extra[0].isdigit() else 5
    with open(_sample_path(), "r", encoding="utf-8") as handle:
        text = handle.read()
    result = compress_document(text, budget)
    print(json.dumps({
        "kept": result.kept_ids(),
        "budget": budget,
        "coverage": result.coverage,
        "trace": result.trace.to_dict() if result.trace else None,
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
    cli.register(_Command("compress-text", "用 FluxCompressor 压缩真实文档", _cmd_compress, "axima-compress"))
