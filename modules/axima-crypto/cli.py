"""axima-crypto 的 axima-cli 插件 / CLI plugin."""
from __future__ import annotations
import json
from crypto import Commitment, MerkleTree

def _cmd_commit(args) -> int:
    c = Commitment.create("Axima")
    print(json.dumps({"commitment": c.to_dict(), "verify_ok": c.verify("Axima"),
                      "verify_wrong": c.verify("Other")}, ensure_ascii=False, indent=2))
    return 0


def _cmd_merkle(args) -> int:
    items = list(args.extra) or ["A", "B", "C", "D"]
    tree = MerkleTree(items)
    p = tree.proof(0)
    print(json.dumps({"root": tree.root, "proof0": p.to_dict(), "verified": p.verify(tree.root)},
                     ensure_ascii=False, indent=2))
    return 0


def register(cli):
    cli.register(__import__("cli").Command("crypto-commit", "Hash commitment", _cmd_commit, "axima-crypto"))
    cli.register(__import__("cli").Command("crypto-merkle", "Merkle proof", _cmd_merkle, "axima-crypto"))
