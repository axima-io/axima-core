<div align="center"><img src="https://raw.githubusercontent.com/alanchan-io/Axima/main/assets/axima-logo.png" width="100" alt="Axima"></div>

# axima-opt · 优化算法库

梯度下降/模拟退火/遗传算法/贪心+动态规划——AI 嘅「求解」引擎，纯标准库自研。

## 这是什么 / What is it

**中文**：`axima-opt` 系自主研究嘅更广方向——系列有数据基础（ds/linalg/info/bpe）、压缩、评测、Agent 生命周期，但缺「求解/优化」呢一层。优化系训练模型同组合决策嘅引擎。纯标准库实现五个算法，全部用**有解析解/已知最优解嘅问题验证**：
- 梯度下降：f=(x-3)² 收敛到 x=3, f=0（解析解）
- 0/1 背包：经典实例最优 220（DP 精确）
- 贪心活动选择：选 4 个不冲突活动
- 遗传算法：最大化 ones 到全 1（最优 10）
- 模拟退火：最小化 Σ(x-2)² 到 cost=0（最优）

**English**: Optimization algorithms — the "solving" layer of AI, missing from the series. Five algorithms, all verified against problems with analytic/known optima: gradient descent (x=3), knapsack (220), greedy activities (4), genetic algorithm (all-ones), simulated annealing (cost=0). Standard library only.

## 如何使用 / How to use

**中文**：

```python
from opt import gradient_descent, quadratic_f, quadratic_grad, knapsack_01

r = gradient_descent(quadratic_f, quadratic_grad, [0.0], lr=0.1)
assert abs(r.point[0] - 3.0) < 1e-3  # 解析最优
assert knapsack_01([60,100,120],[10,20,30],50) == 220
```

**English**: See code above; all deterministic (random algorithms use fixed seeds).

## 真正能在 Agent 上使用 / Callable by real Agents

**中文**：已接入真实宿主（集成测试实测通过）：`axima-cli` 的 `opt-gd` / `opt-knapsack` / `opt-ga` 命令（`discover()` 自动加载）、`axima-mcp` 的 `opt_gd` / `opt_knapsack` / `opt_ga` 工具（标准 `tools/call`）。

**English**: Integrated with `axima-cli` and `axima-mcp`, verified by `test_integration.py`.

## 能力与边界 / Scope and limits

**中文（诚实）**：梯度下降系基础版（无动量/自适应学习率）；模拟退火同遗传算法系随机算法，用固定 seed 保证可复现，但唔保证每次都搵到全局最优（测试问题简单所以到最优）；呢啲系教学/轻量求解，唔系生产级优化框架。

**English (honest)**: Basic gradient descent (no momentum/adaptive LR); SA and GA are stochastic with fixed seeds for reproducibility (test problems are simple so reach optimum); teaching/lightweight, not production-grade.

## 单独使用 / Standalone use

**中文**：克隆即可用，零第三方依赖。运行 `python test_opt.py` 与 `python test_integration.py`。

**English**: Clone and use with zero dependencies. Run both test files.

## 与其他 Axima 技术的关系 / Relation

补系列「求解层」，与 `axima-agent-plan`（任务规划）、`axima-linalg`（线性代数）、`axima-info`（信息论）组成决策技术链。系列总览见 https://github.com/alanchan-io/Axima

## 免费 / Free

Axima 全系列完全免费 / The entire Axima series is free. 纯标准库、零依赖。

## 许可 / License

MIT © 2026 alanchan-io
