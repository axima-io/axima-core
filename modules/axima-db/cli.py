"""axima-db 的 axima-cli 插件 / CLI plugin."""

from __future__ import annotations

import json
from typing import Any

from db import BPlusTree, Database


def _cmd_bptree(args) -> int:
    extra = list(args.extra)
    n = int(extra[0]) if extra and extra[0].isdigit() else 20
    tree = BPlusTree(order=4)
    for i in range(n):
        tree.insert(i, f"v{i}")
    print(json.dumps({
        "inserted": n,
        "get_0": tree.get(0),
        "range_5_10": tree.range(5, 10),
    }, ensure_ascii=False, indent=2))
    return 0


def _cmd_table(args) -> int:
    db = Database()
    table = db.create_table("users", "id")
    for i, name in [(1, "Axima"), (2, "CJK"), (3, "RAG")]:
        table.insert({"id": i, "name": name, "score": i * 10})
    print(json.dumps({
        "all": table.to_dict()["rows"],
        "score_gt_10": table.query("score", "gt", 10),
        "range_1_2": table.range_query(1, 2),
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
    cli.register(_Command("db-bptree", "演示 B+树索引与范围查询", _cmd_bptree, "axima-db"))
    cli.register(_Command("db-table", "演示表查询与主键范围查询", _cmd_table, "axima-db"))
