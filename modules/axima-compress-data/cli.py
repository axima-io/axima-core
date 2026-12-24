"""axima-compress-data 的 axima-cli 插件 / CLI plugin."""

from __future__ import annotations

import json
from typing import Any

from data import compress_data, rebuild


def _cmd_compress(args) -> int:
    extra = list(args.extra)
    budget = int(extra[0]) if extra and extra[0].isdigit() else 5
    # 用内置真实配置样例（避免依赖外部文件）
    sample = {
        "id": 1, "name": "Axima", "version": "0.1.0", "note": "long text",
        "meta": {"tags": ["a", "b", "c"], "enabled": True, "count": 5},
    }
    result = compress_data(sample, budget)
    print(json.dumps({
        "kept": [f.to_dict() for f in result.kept],
        "rebuilt": rebuild(result),
        "coverage": result.coverage,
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
    cli.register(_Command("data-compress", "压缩结构化数据（类型保真）", _cmd_compress, "axima-compress-data"))
