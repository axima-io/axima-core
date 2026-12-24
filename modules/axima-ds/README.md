<div align="center"><img src="https://raw.githubusercontent.com/alanchan-io/Axima/main/assets/axima-logo.png" width="100" alt="Axima"></div>

# axima-ds · 确定性数据结构库

四个计算机科学经典数据结构，纯标准库自研：Merkle Tree / Bloom Filter / 一致性哈希 / HyperLogLog。

## 这是什么 / What is it

**中文**：`axima-ds` 系跳出 Agent/压缩方向嘅基础技术库。提供四个确定性数据结构：
- **MerkleTree**：可验证完整性，生成/验证包含证明（支撑 proof/audit 嘅底层）
- **BloomFilter**：概率成员查询，无假阴性（实测假阳性 15/1000）
- **ConsistentHash**：分布式分片，加节点迁移仅 ~14%（理想最小迁移）
- **HyperLogLog**：大规模基数估计，1000 元素误差 0.2%

全部纯标准库、确定性、可复现。

**English**: Four deterministic data structures, standard library only: MerkleTree (verifiable proofs), BloomFilter (no false negatives), ConsistentHash (minimal migration), HyperLogLog (cardinality estimation, 0.2% error on 1000 items).

## 如何使用 / How to use

**中文**：

```python
from ds import MerkleTree, BloomFilter, ConsistentHash, HyperLogLog

tree = MerkleTree([b"Axima", b"CJK", b"RAG"])
proof = tree.proof(0)
assert MerkleTree.verify(proof)

bf = BloomFilter(100); bf.add("axima")
assert "axima" in bf

ch = ConsistentHash(["n1", "n2", "n3"])
print(ch.get_node("key1"))

h = HyperLogLog()
for i in range(1000): h.add(f"user-{i}")
print(h.count())  # ~1000
```

**English**: See code above; all classes are self-contained and deterministic.

## 真正能在 Agent 上使用 / Callable by real Agents

**中文**：已接入真实宿主（集成测试实测通过）：`axima-cli` 的 `ds-merkle` / `ds-bloom` 命令（`discover()` 自动加载）、`axima-mcp` 的 `ds_merkle` / `ds_bloom` / `ds_hash` 工具（标准 `tools/call`）。

**English**: Integrated with `axima-cli` and `axima-mcp`, verified by `test_integration.py`.

## 能力与边界 / Scope and limits

**中文（诚实）**：BloomFilter 有假阳性（可调 fp_rate）、HyperLogLog 系近似估计（非精确基数）；呢个系概率数据结构嘅固有取舍，数字实测列出。Merkle/ConsistentHash 系确定性精确嘅。

**English (honest)**: BloomFilter has false positives (tunable), HyperLogLog is approximate (not exact cardinality) — inherent tradeoffs of probabilistic structures, measured and reported. Merkle and ConsistentHash are deterministic and exact.

## 单独使用 / Standalone use

**中文**：克隆即可用，零第三方依赖。运行 `python test_ds.py` 与 `python test_integration.py`。

**English**: Clone and use with zero dependencies. Run both test files.

## 与其他 Axima 技术的关系 / Relation

底层数据结构，支撑 `axima-proof`（Merkle 承诺）、`axima-audit`（hash 链）、`axima-rag`（概率查询）。系列总览见 https://github.com/alanchan-io/Axima

## 免费 / Free

Axima 全系列完全免费 / The entire Axima series is free. 纯标准库、零依赖。

## 许可 / License

MIT © 2026 alanchan-io
