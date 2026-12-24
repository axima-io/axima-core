# axima-consensus · 分布式共识模拟

Raft 风格领导人选举、多数派投票、复制日志与提交。确定性单线程模拟。

## 这是什么 / What is it

**中文**：`axima-consensus` 补齐 Axima 的分布式共识层。`Cluster` 中节点通过 `elect` 进行任期+多数派投票选主，`replicate` 追加并在多数派复制后提交日志，`committed_commands` 读出已达成共识的命令。确定性可复现。

**English**: `axima-consensus` simulates Raft-style leader election, majority voting and replicated log commit deterministically.

## 如何使用 / How to use

```python
from consensus import Cluster
c = Cluster(["a", "b", "c"])
camp = c.elect("a")
assert camp.won and c.replicate("set x=1")
assert c.committed_commands() == ["set x=1"]
```

## 边界 / Limits

**中文**：教学级简化模型——无网络分区/消息延迟/日志冲突消解/持久化；不可用于生产共识。

**English**: Simplified educational model — no partitions, delays, log conflict resolution or persistence; not for production.

## 免费 / Free

Axima 全系列完全免费。

## 许可 / License

MIT © 2026 alanchan-io
