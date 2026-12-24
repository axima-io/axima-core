"""axima-cron 的 axima-cli 插件."""
from __future__ import annotations
import json
from cron import CronExpr, cr_next

def _cmd_next(args) -> int:
    expr = args.extra[0] if args.extra else "0 9 * * *"
    after = args.extra[1] if len(args.extra) > 1 else "2026-01-01T10:00:00+00:00"
    print(json.dumps({"expr": expr, "after": after, "next": cr_next(expr, after)}, ensure_ascii=False, indent=2))
    return 0


def register(cli):
    cli.register(__import__("cli").Command("time-next", "Next cron trigger", _cmd_next, "axima-cron"))
