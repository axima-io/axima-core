<div align="center"><img src="https://raw.githubusercontent.com/alanchan-io/Axima/main/assets/axima-logo.png" width="100" alt="Axima"></div>

# axima-diff · 增量差分协议

Myers 最少编辑脚本 + 可验证 patch——代码/文档版本对比，纯标准库自研。

## 这是什么 / What is it

**中文**：`axima-diff` 系跳出 Agent/压缩方向嘅差分技术。用 Myers 算法求两段文本间嘅最少编辑脚本（keep/delete/insert），`apply` 可从原文还原目标；`make_patch` 用 hash 承诺绑定 base/target/操作序列，篡改可检出。真实 Axima 文本实测：插入一行得 4 ops、roundtrip 正确、patch 验证通过。

**English**: Myers minimum edit script + verifiable patches. `diff()` produces keep/delete/insert ops; `apply()` restores; `make_patch()` binds base/target/ops with a hash commitment. Real Axima text: insert-one-line = 4 ops, roundtrip and patch verification pass.

## 如何使用 / How to use

**中文**：

```python
from diff import diff, apply, make_patch, verify_patch

a = "Axima 压缩\n零模型"
b = "Axima 压缩\n零模型\n零成本"
ops = diff(a, b)
assert apply(a, ops) == b
patch = make_patch(a, b)
assert verify_patch(patch, a, b)
```

**English**: See code above; all functions are self-contained and deterministic.

## 真正能在 Agent 上使用 / Callable by real Agents

**中文**：已接入真实宿主（集成测试实测通过）：`axima-cli` 的 `diff-texts` 命令（`discover()` 自动加载）、`axima-mcp` 的 `diff_patch` 工具（标准 `tools/call`）。

**English**: Integrated with `axima-cli` and `axima-mcp`, verified by `test_integration.py`.

## 能力与边界 / Scope and limits

**中文（诚实）**：Myers 求嘅系「行级最少编辑脚本」，按行对比，唔做词级/字符级细粒度 diff；patch 承诺保证「patch 没被篡改」，唔保证「原文可信」（base_hash 只系绑定，唔系认证）。

**English (honest)**: Myers produces line-level minimum edit script (not word/char level); patch commitment guarantees integrity, not authenticity of the base text.

## 单独使用 / Standalone use

**中文**：克隆即可用，零第三方依赖。运行 `python test_diff.py` 与 `python test_integration.py`。

**English**: Clone and use with zero dependencies. Run both test files.

## 与其他 Axima 技术的关系 / Relation

差分技术，与 `axima-reversible`（可逆压缩）、`axima-ds`（Merkle 承诺）互补。系列总览见 https://github.com/alanchan-io/Axima

## 免费 / Free

Axima 全系列完全免费 / The entire Axima series is free. 纯标准库、零依赖。

## 许可 / License

MIT © 2026 alanchan-io
