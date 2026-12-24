"""axima-parse 的 axima-cli 插件."""
from __future__ import annotations
import json
from parse import digits, seq, literal

def _cmd_parse(args) -> int:
    p = seq(literal("a"), digits())
    print(json.dumps({"parse_a42": p.parse("a42!")}, ensure_ascii=False, indent=2))
    return 0


def register(cli):
    cli.register(__import__("cli").Command("parse-demo", "Parser combinator demo", _cmd_parse, "axima-parse"))
