<div align="center"><img src="https://raw.githubusercontent.com/alanchan-io/Axima/main/assets/axima-logo.png" width="100" alt="Axima"></div>

# axima-suite · 端到端可复现基准

把 Axima 所有压缩模块放到同一条可复现流水线：固定真实语料 → 真实调用每个模块 → 明示口径计分 → 跑两次确定性校验 → 整轮结果 hash 承诺。谁拿到同语料同模块，都能重跑复算出同一承诺；篡改任一结果即验不过。

> 实测数据见 [REAL_DATA.md](REAL_DATA.md)：7 模块 21 结果、全确定性、承诺/复现/反向篡改验证，全部真实运行得出。

## 这是什么 / What is it

**中文**：这是 Axima 的**元层基准**——不是又一个压缩器，而是把所有压缩器（compress / quality / hierarchical / code / doc / data / reversible）用统一协议跑一遍的评测台。核心价值三点：
- **真实接入**：用 importlib 从源文件加载真实兄弟模块并调用，不是 mock、不是一次性代码检测。
- **口径诚实**：不同压缩对象（句子 / 代码 / 结构化数据 / 无损字节流）不可硬塞同一数字。分 `text`/`structure`/`lossless` 三轨，每条结果标注 `score_kind`，只同口径排序，跨轨仅并列展示不比优劣。
- **可复现 + 防篡改**：整轮结果规范化 JSON 的 SHA-256 承诺；重跑复算一致；改分数/改语料指纹即验不过（反向验证写入测试）。

**English**: A meta-benchmark that runs every Axima compressor through one reproducible pipeline: fixed real corpus -> real module calls -> explicit-ruler scoring -> run-twice determinism check -> hash commitment. Different compression targets are scored on separate tracks with explicit rulers; never compare across rulers. Re-running reproduces the identical commitment; tampering fails verification.

## 如何使用 / How to use

**中文**：

```python
import suite

run = suite.run_suite("..")            # 真实加载兄弟模块跑一轮
print(suite.verify(run))               # True：承诺成立且全确定性
print(suite.compare_table(run))        # 真实 Markdown 对比表
print(suite.reproduce(run, "..").commitment == run.commitment)  # True：可复现
```

单独 `python test_suite.py`（9 算法测试）与 `python test_integration.py`（4 集成测试）。

**English**: See code above. All deterministic and verifiable.

## 真正能在 Agent 上使用 / Callable by real Agents

**中文**：已接入真实宿主（集成测试实测通过）：`axima-cli` 的 `suite-run` / `suite-verify` / `suite-reproduce`（`discover()` 自动加载）、`axima-mcp` 的 `suite_run` / `suite_verify` / `suite_reproduce`（标准 `tools/call`，handler 返回 JSON 字符串）。

**English**: Integrated with `axima-cli` and `axima-mcp`, verified by `test_integration.py`.

## 能力与边界 / Scope and limits

**中文（诚实）**：语料固定 8 句、budget 2-4，属可复现演示级，不是学术大规模 benchmark；text 轨保真是「信息单元覆盖」，非语义理解；structure 轨的 1.0 表示「符号/标题/类型验证通过」，不等于压缩得好（code/doc 样例小，骨架保留全部行数，reduction=0 如实记录）；承诺保证「结果未被篡改 + 可复算」，不保证「模块本身是最优」。

**English (honest)**: Small fixed corpus (8 sentences), demo-grade not academic. Fidelity = unit coverage, not semantic understanding. Structure-track 1.0 = verification passed, not "compressed well". Commitment guarantees integrity/reproducibility, not optimality.

## 单独使用 / Standalone use

**中文**：纯标准库、零第三方依赖。suite 是编排层，运行需兄弟模块仓库在同级目录（`run_suite(base_dir)` 指向其父目录）。运行两个测试文件即可。

**English**: Standard library only. As an orchestration layer it needs sibling repos in the parent directory. Run both test files.

## 与其他 Axima 技术的关系 / Relation

与 `axima-corpus`（静态语料尺，duck typing 假模块）、`axima-benchmark`（基准定义）、`axima-proof` / `axima-audit`（可验证承诺）互补：suite = 真实模块 + 端到端 + 可复现承诺。系列总览见 https://github.com/alanchan-io/Axima

## 免费 / Free

Axima 全系列完全免费 / The entire Axima series is free. 纯标准库、零依赖。

## 许可 / License

MIT © 2026 alanchan-io
