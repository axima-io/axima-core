"""axima-compress-code 的 axima-cli 插件 / CLI plugin for axima-cli.

参数用位置形式（args.extra），不依赖 __file__ / from cli import Command，
兼容 discover() 用 exec 加载。
"""

from __future__ import annotations

import json
import os
from typing import Any

from code import compress_code


def _sample_path() -> str:
    try:
        here = os.path.dirname(os.path.abspath(__file__))
    except NameError:
        here = os.path.join(os.path.dirname(os.getcwd()), "axima-compress-code")
    return os.path.join(here, "sample.py")


def _cmd_skeleton(args) -> int:
    extra = list(args.extra)
    path = extra[0] if extra else _sample_path()
    with open(path, "r", encoding="utf-8") as handle:
        source = handle.read()
    skeleton = compress_code(source)
    print(json.dumps(skeleton.to_dict(), ensure_ascii=False, indent=2))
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
    cli.register(_Command("code-skeleton", "把代码压成符号骨架", _cmd_skeleton, "axima-compress-code"))
