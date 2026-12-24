"""axima-crdt 的 axima-cli 插件 / CLI plugin."""
from __future__ import annotations
import json
from crdt import GCounter, ORSet

def _cmd_sync(args) -> int:
    a, b = GCounter("A"), GCounter("B")
    a.increment(3); b.increment(5)
    m = a.merge(b)
    print(json.dumps({"a": a.to_dict(), "b": b.to_dict(), "merged": m.to_dict(),
                      "value": m.value, "commutative": a.merge(b).fingerprint == b.merge(a).fingerprint},
                     ensure_ascii=False, indent=2))
    return 0


def _cmd_orset(args) -> int:
    a, b = ORSet("A"), ORSet("B")
    a.add("apple"); a.add("banana"); b.add("cherry")
    m = a.merge(b)
    print(json.dumps({"value": m.value, "converged": a.merge(b).fingerprint == b.merge(a).fingerprint},
                     ensure_ascii=False, indent=2))
    return 0


def register(cli):
    cli.register(__import__("cli").Command("crdt-sync", "GCounter merge convergence", _cmd_sync, "axima-crdt"))
    cli.register(__import__("cli").Command("crdt-orset", "ORSet concurrent merge", _cmd_orset, "axima-crdt"))
