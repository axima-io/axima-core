"""axima-workflow 的 axima-cli 插件 / CLI 插件。"""

from __future__ import annotations

import json
from typing import Any

import workflow as wf


def _cmd_run(args) -> int:
    result = wf.demo_workflow().run({})
    print(json.dumps({
        "success": result.success, "verify": wf.verify(result),
        "commitment": result.commitment(),
        "receipts": [r.to_dict() for r in result.receipts],
        "final_context": result.final_context,
    }, ensure_ascii=False, indent=2))
    return 0


def _cmd_fail(args) -> int:
    extra = list(args.extra)
    step = extra[0] if extra else "publish"
    result = wf.demo_workflow().run({}, fail_at=step)
    print(json.dumps({
        "fail_at": step, "success": result.success, "verify": wf.verify(result),
        "commitment": result.commitment(),
        "statuses": [r.status for r in result.receipts],
        "final_context": result.final_context,
    }, ensure_ascii=False, indent=2))
    return 0


def _cmd_verify(args) -> int:
    result = wf.demo_workflow().run({})
    ok = wf.verify(result)
    print(json.dumps({"verify": ok, "commitment": result.commitment()}, ensure_ascii=False))
    return 0 if ok else 1


class _Command:
    def __init__(self, name, description, handler, module):
        self.name = name
        self.description = description
        self.handler = handler
        self.module = module

    def to_dict(self):
        return {"name": self.name, "description": self.description, "module": self.module}


def register(cli: Any) -> None:
    cli.register(_Command("wf-run", "跑可验证工作流（build→verify→publish）并输出凭证链", _cmd_run, "axima-workflow"))
    cli.register(_Command("wf-fail", "注入失败并验证倒序回滚凭证", _cmd_fail, "axima-workflow"))
    cli.register(_Command("wf-verify", "复算校验工作流凭证链", _cmd_verify, "axima-workflow"))
