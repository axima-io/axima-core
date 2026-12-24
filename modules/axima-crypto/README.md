# axima-crypto · 系统密码学原语

承诺方案、Merkle 包含证明、Shamir 秘密共享、HMAC 消息认证。纯标准库。

## 这是什么 / What is it

**中文**：`axima-crypto` 补齐 Axima 的密码学原语层，基于 `hashlib` / `hmac` / `secrets`：哈希承诺（隐藏 + 可揭示验证）、Merkle 树与包含证明、(t, n) Shamir 秘密共享、HMAC 对称签名。用于教学与可验证性基础设施。

**English**: `axima-crypto` provides hash commitments, Merkle inclusion proofs, Shamir secret sharing and HMAC auth, built on the standard library.

## 如何使用 / How to use

```python
from crypto import Commitment, MerkleTree, split_secret, combine_secret
c = Commitment.create("hello")
assert c.verify("hello") and not c.verify("other")
tree = MerkleTree(["a", "b", "c"])
assert tree.proof(1).verify(tree.root)
shares = split_secret(12345, threshold=3, shares=5)
assert combine_secret(shares[:3]) == 12345
```

## 边界 / Limits

**中文**：教学/概念级实现，非生产密码库。Shamir 用大素数有限域、哈希为 SHA-256、签名为对称 HMAC（无公钥体系）；生产环境请用 audited 库。

**English**: Educational/conceptual, not production cryptography. Symmetric HMAC (no public-key), SHA-256; use audited libraries in production.

## 免费 / Free

Axima 全系列完全免费，不收取任何费用。

## 许可 / License

MIT © 2026 alanchan-io
