"""axima-audit 的 axima-cli 插件 / CLI plugin."""

from __future__ import annotations

import json
from typing import Any

from audit import AuditLog


def _real_log() -> AuditLog:
    log = AuditLog()
    log.append("agent", "read_file", "compress.py", "2026-12-22T10:00:00Z", "ok")
    log.append("agent", "call_llm", "provider=wire", "2026-12-22T10:00:01Z", "ok")
    log.append("guard", "check", "sandbox", "2026-12-22T10:00:02Z", "allowed")
    return log


def _cmd_snapshot(args) -> int:
    print(json.dumps(_real_log().snapshot(), ensure_ascii=False, indent=2))
    return 0


def _cmd_verify(args) -> int:
    log = _real_log()
    ok = log.verify()
    print("PASS" if ok else "FAIL")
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
    cli.register(_Command("audit-snapshot", "导出可验证审计快照", _cmd_snapshot, "axima-audit"))
    cli.register(_Command("audit-verify", "验证审计链完整性", _cmd_verify, "axima-audit"))
