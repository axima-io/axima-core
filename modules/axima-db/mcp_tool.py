"""axima-db 的 MCP 工具 / MCP tools. handler 返回 JSON 字符串。"""

from __future__ import annotations

import json
from typing import Any

from db import BPlusTree, Database


def _bptree(args: dict) -> str:
    items = args.get("items") or [{"key": i, "value": f"v{i}"} for i in range(10)]
    tree = BPlusTree(order=4)
    for item in items:
        tree.insert(item["key"], item.get("value"))
    lo = args.get("lo", 0)
    hi = args.get("hi", 5)
    return json.dumps({
        "count": len(items),
        "range": tree.range(lo, hi),
    }, ensure_ascii=False)


def _table(args: dict) -> str:
    rows = args.get("rows") or [
        {"id": 1, "name": "Axima", "score": 10},
        {"id": 2, "name": "CJK", "score": 20},
    ]
    db = Database()
    table = db.create_table("t", "id")
    for row in rows:
        table.insert(row)
    return json.dumps({
        "rows": table.to_dict()["rows"],
        "gt_10": table.query("score", "gt", 10),
    }, ensure_ascii=False)


def register(server: Any) -> None:
    from mcp import Tool

    server.register(Tool("db_bptree", "B+树索引与范围查询",
        {"type": "object", "properties": {"items": {"type": "array"}, "lo": {}, "hi": {}}}, _bptree))
    server.register(Tool("db_table", "表查询（对比暴力扫描）",
        {"type": "object", "properties": {"rows": {"type": "array"}}}, _table))
