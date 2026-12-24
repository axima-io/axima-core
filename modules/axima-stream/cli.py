"""axima-stream 的 axima-cli 插件 / CLI plugin."""

from __future__ import annotations

import json
import os
from typing import Any

from stream import StreamCompressor


def _sample_path() -> str:
    try:
        here = os.path.dirname(os.path.abspath(__file__))
    except NameError:
        here = os.path.join(os.path.dirname(os.getcwd()), "axima-stream")
    return os.path.join(here, "sample.txt")


def _cmd_run(args) -> int:
    extra = list(args.extra)
    capacity = int(extra[0]) if extra and extra[0].isdigit() else 4
    with open(_sample_path(), "r", encoding="utf-8") as handle:
        lines = [line.strip() for line in handle if line.strip()]
    compressor = StreamCompressor(capacity=capacity)
    receipts = [compressor.feed(line).to_dict() for line in lines]
    print(json.dumps({
        "state": compressor.state.to_dict(),
        "receipts": receipts,
        "verify": compressor.verify(),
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
    cli.register(_Command("stream-run", "流式压缩真实语料并输出凭证链", _cmd_run, "axima-stream"))
