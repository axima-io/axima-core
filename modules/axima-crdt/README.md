# axima-crdt · 本地优先可验证同步

无中心服务器、无需协调：任意副本以任意顺序合并都收敛到同一状态。

## 这是什么 / What is it

**中文**：`axima-crdt` 补齐 Axima 的「网络与分布式」空白。实现 G-Counter / PN-Counter / LWW-Register / OR-Set / RGA（序列 CRDT），merge 满足交换律、结合律、幂等律（强最终一致），并提供状态指纹验证收敛。纯标准库、零成本、免费。

**English**: `axima-crdt` fills the networking/distributed gap in Axima. Implements GCounter, PNCounter, LWWRegister, ORSet, RGA with commutative/associative/idempotent merges (strong eventual consistency) and state fingerprints to verify convergence.

## 如何使用 / How to use

```python
from crdt import GCounter, ORSet
a, b = GCounter("A"), GCounter("B")
a.increment(3); b.increment(5)
m = a.merge(b)
assert m.value == 8 and a.merge(b).fingerprint == b.merge(a).fingerprint
```

## 边界 / Limits

**中文**：CRDT 基础类型，用于本地优先同步与可验证收敛演示；不含网络传输层、持久化或压缩状态机。

**English**: Core CRDT types for local-first sync and verifiable convergence; no network transport, persistence or state compaction.

## 免费 / Free

Axima 全系列完全免费，不收取任何费用。

## 许可 / License

MIT © 2026 alanchan-io
