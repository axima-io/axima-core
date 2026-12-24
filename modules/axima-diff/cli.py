"""axima-diff 的 axima-cli 插件 / CLI plugin."""

from __future__ import annotations

import json
from typing import Any

from diff import diff, make_patch, verify_patch


def _cmd_diff(args) -> int:
    extra = list(args.extra)
    if len(extra) < 2:
        a = "Axima 可验证压缩\n零模型\n零成本"
        b = "Axima 可验证压缩\n零模型\n零成本\n多轮不漂移"
    else:
        a, b = extra[0], extra[1]
    patch = make_patch(a, b)
    print(json.dumps({
        "ops": [o.to_dict() for o in patch.ops],
        "verified": verify_patch(patch, a, b),
        "commitment": patch.commitment,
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
    cli.register(_Command("diff-texts", "Myers diff 两段文本并生成可验证 patch", _cmd_diff, "axima-diff"))
