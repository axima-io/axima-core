"""统一测试入口 / Unified test entry point.

运行全部测试，全部通过则打印 ``[PASS] axima-db all tests passed``。

B+树对照 sorted dict、查询对照暴力扫描、事务原子性、持久化 round-trip。
纯标准库。
"""

from __future__ import annotations

import os
import random
import sys
import tempfile
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from db import BPlusTree, Database, Table


def _random_data(n=200):
    rng = random.Random(42)
    keys = rng.sample(range(1000), n)
    return {k: f"v{k}" for k in keys}


def test_bptree_lookup_vs_oracle() -> None:
    data = _random_data()
    tree = BPlusTree(order=4)
    for k, v in data.items():
        tree.insert(k, v)
    assert all(tree.get(k) == v for k, v in data.items())
    assert tree.get(9999) is None
    print(f"    [INFO] B+tree {len(data)} keys lookup == dict")


def test_bptree_range_vs_oracle() -> None:
    data = _random_data()
    tree = BPlusTree(order=4)
    for k, v in data.items():
        tree.insert(k, v)
    for lo, hi in [(100, 300), (0, 999), (500, 500)]:
        br = tree.range(lo, hi)
        oracle = [(k, v) for k, v in sorted(data.items()) if lo <= k <= hi]
        assert br == oracle, f"range [{lo},{hi}] 不匹配"
    print("    [INFO] B+tree range == sorted dict (3 ranges)")


def test_bptree_update() -> None:
    tree = BPlusTree()
    tree.insert(1, "a")
    tree.insert(1, "b")
    assert tree.get(1) == "b"


def test_bptree_invalid_order() -> None:
    try:
        BPlusTree(order=2)
        raise AssertionError("expected ValueError")
    except ValueError:
        pass


def test_table_query_vs_bruteforce() -> None:
    db = Database()
    table = db.create_table("t", "id")
    for i in range(50):
        table.insert({"id": i, "score": i * 3})
    for op, value in [("eq", 30), ("gt", 100), ("le", 30)]:
        result = table.query("score", op, value)
        oracle = [r for r in table.rows.values() if (
            r["score"] == value if op == "eq" else
            r["score"] > value if op == "gt" else
            r["score"] <= value
        )]
        assert len(result) == len(oracle)
    print("    [INFO] table query == brute-force scan")


def test_range_query_via_bptree() -> None:
    db = Database()
    table = db.create_table("t", "id")
    for i in range(30):
        table.insert({"id": i, "name": f"n{i}"})
    result = table.range_query(10, 15)
    assert [r["id"] for r in result] == list(range(10, 16))


def test_transaction_rollback() -> None:
    db = Database()
    table = db.create_table("users", "id")
    table.insert({"id": 1, "name": "Axima"})
    db.begin()
    table.insert({"id": 2, "name": "Temp"})
    assert len(table.rows) == 2
    assert db.rollback() is True
    assert len(db.table("users").rows) == 1
    assert db.table("users").get(2) is None


def test_transaction_commit() -> None:
    db = Database()
    table = db.create_table("t", "id")
    db.begin()
    table.insert({"id": 1, "name": "kept"})
    db.commit()
    assert len(table.rows) == 1
    assert db.rollback() is False  # 无活动事务


def test_persistence_roundtrip() -> None:
    db = Database()
    table = db.create_table("users", "id")
    table.insert({"id": 1, "name": "Axima", "tags": ["a", "b"]})
    table.insert({"id": 2, "name": "CJK"})
    path = os.path.join(tempfile.gettempdir(), "axima_db_test.json")
    db.save(path)
    loaded = Database.load(path)
    os.remove(path)
    assert loaded.table("users").get(1)["tags"] == ["a", "b"]
    assert len(loaded.table("users").rows) == 2
    print("    [INFO] save/load roundtrip OK")


def test_duplicate_table() -> None:
    db = Database()
    db.create_table("t", "id")
    try:
        db.create_table("t", "id")
        raise AssertionError("expected ValueError")
    except ValueError:
        pass


def test_missing_pk() -> None:
    db = Database()
    table = db.create_table("t", "id")
    try:
        table.insert({"name": "no id"})
        raise AssertionError("expected ValueError")
    except ValueError:
        pass


def main() -> int:
    tests = [
        test_bptree_lookup_vs_oracle,
        test_bptree_range_vs_oracle,
        test_bptree_update,
        test_bptree_invalid_order,
        test_table_query_vs_bruteforce,
        test_range_query_via_bptree,
        test_transaction_rollback,
        test_transaction_commit,
        test_persistence_roundtrip,
        test_duplicate_table,
        test_missing_pk,
    ]
    failures = 0
    for fn in tests:
        try:
            fn()
            print(f"[PASS] {fn.__name__}")
        except Exception:
            failures += 1
            print(f"[FAIL] {fn.__name__}")
            traceback.print_exc()
    if failures:
        print(f"[FAIL] axima-db: {failures} failed")
        return 1
    print("[PASS] axima-db all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
