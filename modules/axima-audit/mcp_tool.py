"""axima-audit 的 MCP 工具 / MCP tools. handler 返回 JSON 字符串。"""

from __future__ import annotations

import json
from typing import Any

from audit import AuditLog


def _build(args: dict) -> str:
    log = AuditLog()
    for event in args.get("events") or []:
        log.append(
            event.get("actor", "agent"),
            event.get("action", "action"),
            event.get("detail", ""),
            event.get("timestamp", ""),
            event.get("result", "ok"),
        )
    return json.dumps(log.snapshot(), ensure_ascii=False)


def _verify(args: dict) -> str:
    events = args.get("events") or []
    log = AuditLog()
    for event in events:
        log.append(
            event.get("actor", "agent"),
            event.get("action", "action"),
            event.get("detail", ""),
            event.get("timestamp", ""),
            event.get("result", "ok"),
        )
    return json.dumps({"ok": log.verify(), "head": log.head, "count": len(log.events)}, ensure_ascii=False)


def register(server: Any) -> None:
    from mcp import Tool

    schema = {"type": "object", "properties": {
        "events": {"type": "array", "items": {"type": "object"}},
    }}
    server.register(Tool("audit_build", "构建 append-only 审计链并导出快照", schema, _build))
    server.register(Tool("audit_verify", "验证审计链完整性", schema, _verify))
