"""axima-verify 的 MCP 工具 / MCP 工具。handler 返回 JSON 字符串。"""

from __future__ import annotations

import json
from typing import Any

import verify as vf


def _diff(args: dict) -> str:
    r = vf.flux_snapshot_report()
    return json.dumps({
        "name": r.name, "verify": vf.verify(r), "equivalent": r.equivalent,
        "agreement": r.agreement, "exact_equal": r.exact_equal,
        "punctuation_only": r.punctuation_only, "mismatch": r.mismatch,
        "commitment": r.commitment, "items": [x.to_dict() for x in r.items],
        "table": vf.report_table(r),
    }, ensure_ascii=False)


def _check(args: dict) -> str:
    r = vf.flux_snapshot_report()
    return json.dumps({
        "equivalent": r.equivalent, "agreement": r.agreement,
        "mismatch": r.mismatch, "verify": vf.verify(r), "commitment": r.commitment,
    }, ensure_ascii=False)


def _generic(args: dict) -> str:
    """通用双实现差分：Handler 直接传入 out_a/out_b 验证任意「一致」声明。"""
    a = args.get("out_a") or {}
    b = args.get("out_b") or {}
    fields = args.get("fields")
    r = vf.verify_equivalence(args.get("name", "custom"), args.get("input") or {}, a, b, fields)
    return json.dumps(r.to_dict(), ensure_ascii=False)


def register(server: Any) -> None:
    from mcp import Tool

    empty = {"type": "object", "properties": {}}
    generic = {
        "type": "object",
        "properties": {
            "name": {"type": "string"}, "input": {"type": "object"},
            "out_a": {"type": "object"}, "out_b": {"type": "object"},
            "fields": {"type": "array", "items": {"type": "string"}},
        },
    }
    server.register(Tool("verify_diff", "Flux 双实现逐字段差分报告", empty, _diff))
    server.register(Tool("verify_check", "校验等价性承诺与一致率", empty, _check))
    server.register(Tool("verify_generic", "通用双实现等价性差分验证", generic, _generic))
