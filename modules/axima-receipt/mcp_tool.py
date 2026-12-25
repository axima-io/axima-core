"""axima-receipt 的 MCP 工具 / MCP tools. handler 返回 JSON 字符串。"""

from __future__ import annotations

import json
from typing import Any

from receipt import verify_receipt


def _get_receipt(args: dict):
    if isinstance(args.get("receipt"), dict):
        return args["receipt"]
    raw = args.get("receipt_json")
    if isinstance(raw, str):
        return json.loads(raw)
    raise ValueError("receipt (object) or receipt_json (string) is required")


def _verify(args: dict) -> str:
    try:
        receipt = _get_receipt(args)
    except Exception as exc:
        return json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False)
    report = verify_receipt(receipt, source_text=args.get("source_text"), output_text=args.get("output_text"))
    return json.dumps(report.to_dict(), ensure_ascii=False)


def _inspect(args: dict) -> str:
    try:
        receipt = _get_receipt(args)
    except Exception as exc:
        return json.dumps({"error": str(exc)}, ensure_ascii=False)
    comp = receipt.get("compression", {})
    cert = receipt.get("certificate", {})
    return json.dumps({
        "schema": receipt.get("schema"),
        "engine": comp.get("engine"),
        "coverage": comp.get("coverage"),
        "fidelity": comp.get("fidelity"),
        "grade": cert.get("grade"),
        "commitment": receipt.get("commitment"),
    }, ensure_ascii=False)


def register(server: Any) -> None:
    from mcp import Tool

    schema = {
        "type": "object",
        "properties": {
            "receipt": {"type": "object"},
            "receipt_json": {"type": "string"},
            "source_text": {"type": "string"},
            "output_text": {"type": "string"},
        },
    }
    server.register(Tool("receipt_verify", "独立复核 Axima 收据", schema, _verify))
    server.register(Tool("receipt_inspect", "查看收据摘要", schema, _inspect))
