"""axima-receipt 的 axima-cli 插件 / CLI plugin."""

from __future__ import annotations

import json
from typing import Any

from receipt import verify_receipt


def _parse_extra(extra):
    """解析 extra：[file] [--source S] [--output O] [--json]"""
    path, source, output, as_json = None, None, None, False
    i = 0
    while i < len(extra):
        tok = extra[i]
        if tok == "--source" and i + 1 < len(extra):
            source = extra[i + 1]
            i += 2
        elif tok == "--output" and i + 1 < len(extra):
            output = extra[i + 1]
            i += 2
        elif tok == "--json":
            as_json = True
            i += 1
        elif path is None:
            path = tok
            i += 1
        else:
            i += 1
    return path, source, output, as_json


def _load_json(path):
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def _read_opt(path):
    if not path:
        return None
    with open(path, "r", encoding="utf-8") as fh:
        return fh.read()


def _cmd_verify(args) -> int:
    path, source, output, as_json = _parse_extra(list(args.extra))
    if not path:
        print("usage: receipt-verify <receipt.json> [--source <src>] [--output <out>] [--json]")
        return 2
    report = verify_receipt(_load_json(path), source_text=_read_opt(source), output_text=_read_opt(output))
    if as_json:
        print(json.dumps(report.to_dict(), ensure_ascii=False, indent=2))
    else:
        for c in report.checks:
            print("[%s] %s %s" % ("PASS" if c.ok else "FAIL", c.name, c.detail))
        print("[%s] receipt verification" % ("PASS" if report.ok else "FAIL"))
    return 0 if report.ok else 1


def _cmd_inspect(args) -> int:
    extra = list(args.extra)
    if not extra:
        print("usage: receipt-inspect <receipt.json>")
        return 2
    receipt = _load_json(extra[0])
    comp = receipt.get("compression", {})
    cert = receipt.get("certificate", {})
    print(json.dumps({
        "schema": receipt.get("schema"),
        "created_at": receipt.get("created_at"),
        "engine": comp.get("engine"),
        "coverage": comp.get("coverage"),
        "fidelity": comp.get("fidelity"),
        "grade": cert.get("grade"),
        "evidence_items": len((receipt.get("evidence") or {}).get("items") or []),
        "audit_events": len((receipt.get("audit") or {}).get("events") or []),
        "commitment": receipt.get("commitment"),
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
    cli.register(_Command("receipt-verify", "独立复核一张 Axima 收据", _cmd_verify, "axima-receipt"))
    cli.register(_Command("receipt-inspect", "查看收据摘要", _cmd_inspect, "axima-receipt"))
