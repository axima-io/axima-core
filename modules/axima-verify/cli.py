"""axima-verify 的 axima-cli 插件 / CLI 插件。"""

from __future__ import annotations

import json
from typing import Any

import verify as vf


def _cmd_diff(args) -> int:
    r = vf.flux_snapshot_report()
    print(json.dumps({
        "name": r.name, "verify": vf.verify(r), "equivalent": r.equivalent,
        "agreement": r.agreement, "exact_equal": r.exact_equal,
        "punctuation_only": r.punctuation_only, "mismatch": r.mismatch,
        "commitment": r.commitment, "items": [x.to_dict() for x in r.items],
        "table": vf.report_table(r),
    }, ensure_ascii=False, indent=2))
    return 0


def _cmd_check(args) -> int:
    extra = list(args.extra)
    if len(extra) >= 2:
        r = vf.run_live(extra[0], extra[1], vf.load_snapshot()["corpus"])
    else:
        r = vf.flux_snapshot_report()
    print(json.dumps({
        "equivalent": r.equivalent, "agreement": r.agreement,
        "mismatch": r.mismatch, "verify": vf.verify(r),
        "commitment": r.commitment,
    }, ensure_ascii=False, indent=2))
    return 0 if vf.verify(r) else 1


class _Command:
    def __init__(self, name, description, handler, module):
        self.name = name
        self.description = description
        self.handler = handler
        self.module = module

    def to_dict(self):
        return {"name": self.name, "description": self.description, "module": self.module}


def register(cli: Any) -> None:
    cli.register(_Command("verify-diff", "Flux 双实现差分：逐字段报告一致率与真实分歧", _cmd_diff, "axima-verify"))
    cli.register(_Command("verify-check", "校验等价性承诺（可传 rust_cli 与 py_module 实时跑）", _cmd_check, "axima-verify"))
