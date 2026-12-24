"""axima-vm 的 axima-cli 插件."""
from __future__ import annotations
import json
from vm import assemble, execute

def _cmd_run(args) -> int:
    src = "; ".join(args.extra) or "PUSH 3; PUSH 4; ADD; HALT"
    prog = assemble(src)
    print(json.dumps({"program": [i.to_dict() for i in prog], "result": execute(prog)}, ensure_ascii=False, indent=2))
    return 0


def register(cli):
    cli.register(__import__("cli").Command("vm-run", "Run bytecode assembly", _cmd_run, "axima-vm"))
