# axima-verify 真实实测数据

> 全部数字由真实运行得出：Rust 核心用 `cargo build --release` 编译 `axima-agent-flux` 得到 `target/release/cli.exe`（零依赖），Python 侧运行 `agent/py_compress.py`；双实现输出写入 `flux_snapshot.json`，再经 `test_verify.py` / `test_integration.py` 差分。7 算法 + 4 集成测试全过，0 失败。

## 被验证的声明
`axima-agent-flux/agent/py_compress.py` 头部：「纯 Python 压缩器 —— Axima-Flux 的后备实现……**核心算法与 Rust 版本一致**」；`is_detail(s)` 注释「**对齐 Rust 版**」。

## 固定真实语料（7 条消息）
含决定句、待办句、撤销+细节冲突句、英文大小写+配置句、重复句、结构化细节句。max_sentences=12。

## 差分结果（真实）

```
commitment   = b8f2a3b159e5589f7eb2e4d39879edf25640e155a4072a45933a1adac9a16d82
strict_equal = 0 / 5   (agreement = 0.0)
punctuation_only = 1
mismatch     = 4
equivalent   = False   ← 「核心算法一致」声明不成立
```

| 字段 | 状态 | Python(fallback) | Rust(核心) |
| --- | --- | --- | --- |
| decisions | punctuation_only | ["我们决定采用 Rust 核心实现，最终定案"] | ["我们决定采用 Rust 核心实现，最终定案。"] |
| todos | mismatch | ["下一步需要跑官方 Compact-Bench 基准测试"] | ["Remember to review the deployment config app=prod.", "下一步需要跑官方 Compact-Bench 基准测试。"] |
| facts | mismatch | ["记得明天要检查 PR-123 的错误码 ERROR_TIMEOUT", "暂时先放一放那个 https://example.com/docs 的方案", "Remember to review the deployment config app=prod.", "系统使用 Python 作为后备压缩方案"] | ["记得明天要检查 PR-123 的错误码 ERROR_TIMEOUT。", "系统使用 Python 作为后备压缩方案。"] |
| dropped_count | mismatch | 1 | 2 |
| compression_ratio | mismatch | 1.0336538461538463 | 1.04 |

## 分歧根因（读源码定位，非猜测）
1. **分类优先级相反**：Rust `classify` 先 `is_revoked` 再 `has_structured_detail`（撤销优先），Python `classify` 先 `is_detail` 再 `revoke`（细节优先）→ 含撤销标记+URL 的句子，Rust 丢弃、Python 保留（facts 分歧）。
2. **英文大小写**：Rust 对 DECISION/TODO 标记 `to_lowercase()` 不敏感，Python 直接 `m in s` 大小写敏感 → "Remember to..." 归类不同（todos 分歧）。
3. **评分公式不同**：Rust `(freq+pos+kind_bonus)*recency`，Python `tf*0.5+pos*0.3+recency*0.2` → 保留名额与 dropped_count 分歧。
4. **句末标点**：Python `split_sentences` 去标点，Rust 保留 → decisions 仅标点差异。

## 反向验证（承诺不可篡改，实测）
| 篡改 | verify |
| --- | --- |
| 改某条差分值 | False |
| 替换 B 实现输出但保留原承诺 | False |
| 原始承诺 | True |

## 通用引擎自检
- 相同输出 → `equivalent=True, agreement=1.0`。
- 仅标点差异 → `exact_equal=0, punctuation_only=1, mismatch=0`。
- 实质分歧 → `mismatch=1, equivalent=False`。

## 诚实边界
- 承诺成立（verify=True）表示「差分报告未被篡改」，**不等于**两实现等价；`equivalent` 字段才回答等价性，实测为 False。
- 快照来自一次真实双实现运行；要现场复算双实现需提供 `AXIMA_FLUX_PY` / `AXIMA_FLUX_RUST_CLI` 走 `run_live`。
