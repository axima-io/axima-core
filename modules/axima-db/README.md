<div align="center"><img src="https://raw.githubusercontent.com/alanchan-io/Axima/main/assets/axima-logo.png" width="100" alt="Axima"></div>

# axima-db · 最小数据库引擎

B+树索引 + 表存储 + 查询 + 事务 + 持久化——「再高一层」嘅系统级技术，纯标准库自研。

## 这是什么 / What is it

**中文**：`axima-db` 系「再高一层」嘅方向——唔再做单个算法，而系用底层数据结构（B+树）构建真正能跑嘅系统。纯标准库实现：B+树索引（分裂/查找/范围查询）、表存储 + 主键索引、查询（eq/ne/lt/le/gt/ge）、事务（copy-on-write 快照）、JSON 持久化。可验证性极强：B+树 200 随机键查找/范围对照 sorted dict 全对、查询对照暴力扫描、事务原子性、持久化 round-trip。

**English**: A "higher layer" system: B+tree index (splits/lookup/range), table storage with primary index, query operators, transactions (copy-on-write) and JSON persistence. Verifiable: B+tree on 200 random keys matches sorted dict, queries match brute-force scan, transaction atomicity and persistence round-trip all tested. Standard library only.

## 如何使用 / How to use

**中文**：

```python
from db import BPlusTree, Database

t = BPlusTree(order=4)
for k in range(100): t.insert(k, f"v{k}")
assert t.get(5) == "v5"
assert [k for k,_ in t.range(10, 20)] == list(range(10, 21))

db = Database()
users = db.create_table("users", "id")
users.insert({"id": 1, "name": "Axima"})
db.begin(); users.insert({"id": 2, "name": "Temp"}); db.rollback()
assert users.get(2) is None
```

**English**: See code above; all operations verifiable against oracle structures.

## 真正能在 Agent 上使用 / Callable by real Agents

**中文**：已接入真实宿主（集成测试实测通过）：`axima-cli` 的 `db-bptree` / `db-table` 命令（`discover()` 自动加载）、`axima-mcp` 的 `db_bptree` / `db_table` 工具（标准 `tools/call`）。

**English**: Integrated with `axima-cli` and `axima-mcp`, verified by `test_integration.py`.

## 能力与边界 / Scope and limits

**中文（诚实）**：呢个系**教学/轻量数据库引擎**，唔系生产级 RDBMS——无 SQL 解析器、无查询优化器、无多表 JOIN、无并发控制（MVCC/锁）、事务用全量深拷贝（小规模适用）。B+树系简化实现（无删除重平衡）。价值系系统级原理嘅可验证实现。

**English (honest)**: Teaching/lightweight engine, not production RDBMS — no SQL parser, query optimizer, JOINs, concurrency control; transactions use full deep-copy (small-scale). B+tree is simplified (no delete rebalancing). Value = verifiable systems-level implementation.

## 单独使用 / Standalone use

**中文**：克隆即可用，零第三方依赖。运行 `python test_db.py` 与 `python test_integration.py`。

**English**: Clone and use with zero dependencies. Run both test files.

## 与其他 Axima 技术的关系 / Relation

系统级方向，用到底层 `axima-ds`（数据结构）、`axima-compiler`（查询解析思路）、`axima-opt`（策略）。系列总览见 https://github.com/alanchan-io/Axima

## 免费 / Free

Axima 全系列完全免费 / The entire Axima series is free. 纯标准库、零依赖。

## 许可 / License

MIT © 2026 alanchan-io
