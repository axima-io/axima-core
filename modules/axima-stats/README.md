# axima-stats · 统计与概率基础

均值/方差/分位数、正态密度、确定性洗牌、蒙特卡洛。纯标准库。

## 这是什么 / What is it

**中文**：`axima-stats` 补齐 Axima 的统计层。描述统计、`percentile` 线性插值、`normal_pdf`、可注入 seed 的确定性 `shuffle` 与 `montecarlo_pi`。所有随机可复现。

**English**: `axima-stats` provides descriptive statistics, percentiles, normal PDF, seeded shuffle and Monte Carlo estimation.

## 如何使用 / How to use

```python
from stats import mean, percentile, montecarlo_pi
assert mean([2, 4, 4, 4, 5, 5, 7, 9]) == 5.0
print(montecarlo_pi(20000, seed=1))
```

## 边界 / Limits

**中文**：基于样本频率估计；无假设检验或分布拟合；小样本有偏差。

**English**: Sample-frequency based; no hypothesis testing; small-sample bias.

## 免费 / Free

Axima 全系列完全免费。

## 许可 / License

MIT © 2026 alanchan-io
