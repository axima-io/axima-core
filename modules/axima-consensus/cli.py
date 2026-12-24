"""axima-consensus 的 axima-cli 插件."""
from __future__ import annotations
import json
from consensus import Cluster

def _cmd_elect(args) -> int:
    c = Cluster(["a", "b", "c"])
    camp = c.elect("a")
    c.replicate("set x=1")
    print(json.dumps({"leader": camp.leader, "term": camp.term, "committed": c.committed_commands()}, ensure_ascii=False, indent=2))
    return 0


def register(cli):
    cli.register(__import__("cli").Command("consensus-elect", "Raft-lite election", _cmd_elect, "axima-consensus"))
