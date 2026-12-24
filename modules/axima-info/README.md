<div align="center"><img src="https://raw.githubusercontent.com/alanchan-io/Axima/main/assets/axima-logo.png" width="100" alt="Axima"></div>

# axima-info · 信息论基础

熵/互信息/KL 散度/交叉熵——Axima「可验证压缩」嘅数学根基，纯标准库自研。

## 这是什么 / What is it

**中文**：`axima-info` 补系列嘅数学基础层。纯标准库实现香农熵、联合熵、条件熵、互信息、KL 散度、交叉熵、PMI。互信息对称性、链式法则、KL≥0 等数学性质全部经测试验证。真实语料（词-标签对）实测 H(X)=2.75、I(X;Y)=0.7044（对称）。呢啲系压缩（熵减）同评测（互信息）嘅理论根基。

**English**: Information theory primitives: entropy, joint/conditional entropy, mutual information, KL divergence, cross-entropy, PMI. Math properties (MI symmetry, chain rule, KL≥0) verified. Real corpus: H(X)=2.75, I(X;Y)=0.7044. The mathematical foundation for compression and evaluation.

## 如何使用 / How to use

**中文**：

```python
from info import entropy, mutual_information, kl_divergence

corpus = [('Axima','tech'), ('压缩','tech'), ('分词','nlp'), ('BM25','nlp')]
print(entropy([p[0] for p in corpus]))     # H(X)
print(mutual_information(corpus))          # I(X;Y) >= 0，对称
print(kl_divergence(['a']*8+['b']*2, ['a']*5+['b']*5))  # > 0
```

**English**: See code above; all functions take sequences and return deterministic floats.

## 真正能在 Agent 上使用 / Callable by real Agents

**中文**：已接入真实宿主（集成测试实测通过）：`axima-cli` 的 `info-entropy` / `info-mi` 命令（`discover()` 自动加载）、`axima-mcp` 的 `info_entropy` / `info_mi` / `info_kl` 工具（标准 `tools/call`）。

**English**: Integrated with `axima-cli` and `axima-mcp`, verified by `test_integration.py`.

## 能力与边界 / Scope and limits

**中文（诚实）**：所有量基于**样本频率估计**，唔系真实分布；小样本会有偏差。KL/PMI 用 eps 平滑避免除零，极端分布下系近似。呢个系确定性、可复现嘅估计，适合相对比较同教学，唔系精确统计推断。

**English (honest)**: All quantities are sample-frequency estimates, not true distributions; small samples bias results. KL/PMI use epsilon smoothing. Deterministic and reproducible, suitable for relative comparison.

## 单独使用 / Standalone use

**中文**：克隆即可用，零第三方依赖。运行 `python test_info.py` 与 `python test_integration.py`。

**English**: Clone and use with zero dependencies. Run both test files.

## 与其他 Axima 技术的关系 / Relation

系列数学基础层，支撑 `axima-compress`（熵减）、`axima-benchmark`（互信息保真度）、`axima-rag`（IDF 本质系信息论）。系列总览见 https://github.com/alanchan-io/Axima

## 免费 / Free

Axima 全系列完全免费 / The entire Axima series is free. 纯标准库、零依赖。

## 许可 / License

MIT © 2026 alanchan-io
