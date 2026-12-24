"""axima-workflow 的 MCP 工具 / MCP 工具。handler 返回 JSON 字符串。"""

from __future__ import annotations

import json
from typing import Any

import workflow as wf


def _run(args: dict) -> str:
    result = wf.demo_workflow().run({})
    return json.dumps({
        "success": result.success, "verify": wf.verify(result),
        "commitment": result.commitment(),
        "receipts": [r.to_dict() for r in result.receipts],
        "final_context": result.final_context,
    }, ensure_ascii=False)


def _fail(args: dict) -> str:
    step = args.get("fail_at", "publish")
    result = wf.demo_workflow().run({}, fail_at=step)
    return json.dumps({
        "fail_at": step, "success": result.success, "verify": wf.verify(result),
        "commitment": result.commitment(),
        "statuses": [r.status for r in result.receipts],
        "final_context": result.final_context,
    }, ensure_ascii=False)


def _verify(args: dict) -> str:
    result = wf.demo_workflow().run({})
    return json.dumps({"verify": wf.verify(result), "commitment": result.commitment()}, ensure_ascii=False)


def register(server: Any) -> None:
    from mcp import Tool

    empty = {"type": "object", "properties": {}}
    fail_schema = {
        "type": "object",
        "properties": {"fail_at": {"type": "string"}},
    }
    server.register(Tool("wf_run", "跑可验证工作流并输出凭证链", empty, _run))
    server.register(Tool("wf_fail", "注入失败并验证倒序回滚凭证", fail_schema, _fail))
    server.register(Tool("wf_verify", "复算校验工作流凭证链", empty, _verify))
