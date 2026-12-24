"""axima-standard 的 axima-cli 插件 / CLI plugin."""

from __future__ import annotations

import json
from typing import Any

from standard import AXIMA_COMPRESS_V1, ScoreSpec, compute_coverage, issue_certificate


def _cmd_grade(args) -> int:
    extra = list(args.extra)
    coverage = float(extra[0]) if extra else 0.8
    spec = ScoreSpec()
    print(json.dumps({
        "coverage": coverage,
        "grade": spec.grade(coverage),
        "min_coverage": AXIMA_COMPRESS_V1.min_coverage,
    }, ensure_ascii=False, indent=2))
    return 0


def _cmd_cert(args) -> int:
    extra = list(args.extra)
    coverage = float(extra[0]) if extra else 0.8
    cert = issue_certificate(_FakeResult(coverage))
    print(json.dumps(cert.to_dict(), ensure_ascii=False, indent=2))
    return 0


class _FakeResult:
    """轻量结果对象（duck typing）"""
    def __init__(self, coverage):
        self.coverage = coverage


class _Command:
    def __init__(self, name, description, handler, module):
        self.name = name
        self.description = description
        self.handler = handler
        self.module = module

    def to_dict(self):
        return {"name": self.name, "description": self.description, "module": self.module}


def register(cli: Any) -> None:
    cli.register(_Command("std-grade", "按评分规范给覆盖率评级", _cmd_grade, "axima-standard"))
    cli.register(_Command("std-cert", "颁发合规证书", _cmd_cert, "axima-standard"))
