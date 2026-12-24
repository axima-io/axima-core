"""axima-opt 的 axima-cli 插件 / CLI plugin."""

from __future__ import annotations

import json
from typing import Any

from opt import (
    genetic_algorithm, gradient_descent, greedy_activity_selection,
    knapsack_01, ones_count, quadratic_f, quadratic_grad, simulated_annealing,
)


def _cmd_gd(args) -> int:
    result = gradient_descent(quadratic_f, quadratic_grad, [0.0], lr=0.1)
    print(json.dumps({**result.to_dict(), "analytic_optimum": 3.0}, ensure_ascii=False, indent=2))
    return 0


def _cmd_knapsack(args) -> int:
    value = knapsack_01([60, 100, 120], [10, 20, 30], 50)
    print(json.dumps({"value": value, "known_optimum": 220}, ensure_ascii=False, indent=2))
    return 0


def _cmd_ga(args) -> int:
    result = genetic_algorithm(ones_count, 10, population_size=20, generations=50)
    print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
    return 0


class _Command:
    def __init__(self, name, description, handler, module):
        self.name = name
        self.description = description
        self.handler = handler
        self.module = module

    def to_dict(self):
        return {"name": self.name, "description": self.description, "module": self.module}


def register(cli: Any) -> None:
    cli.register(_Command("opt-gd", "梯度下降求解（对照解析解）", _cmd_gd, "axima-opt"))
    cli.register(_Command("opt-knapsack", "0/1 背包 DP（对照已知最优）", _cmd_knapsack, "axima-opt"))
    cli.register(_Command("opt-ga", "遗传算法最大化 ones", _cmd_ga, "axima-opt"))
