"""axima-conc 的 axima-cli 插件."""
from __future__ import annotations
import json
from conc import Actor, EventLoop, Mutex

def _cmd_actor(args) -> int:
    a = Actor("counter", lambda x: x + 1)
    for i in range(3): a.send(i)
    print(json.dumps({"log": a.drain()}, ensure_ascii=False, indent=2))
    return 0


def register(cli):
    cli.register(__import__("cli").Command("conc-actor", "Actor mailbox demo", _cmd_actor, "axima-conc"))
