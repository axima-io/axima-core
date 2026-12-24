"""axima-opt 的 MCP 工具 / MCP tools. handler 返回 JSON 字符串。"""

from __future__ import annotations

import json
from typing import Any

from opt import genetic_algorithm, gradient_descent, knapsack_01, ones_count, quadratic_f, quadratic_grad


def _gd(args: dict) -> str:
    start = args.get("start", [0.0])
    result = gradient_descent(quadratic_f, quadratic_grad, [float(x) for x in start], lr=float(args.get("lr", 0.1)))
    return json.dumps({**result.to_dict(), "analytic_optimum": 3.0}, ensure_ascii=False)


def _knapsack(args: dict) -> str:
    values = args.get("values", [60, 100, 120])
    weights = args.get("weights", [10, 20, 30])
    capacity = int(args.get("capacity", 50))
    return json.dumps({"value": knapsack_01(values, weights, capacity)}, ensure_ascii=False)


def _ga(args: dict) -> str:
    length = int(args.get("length", 10))
    result = genetic_algorithm(ones_count, length, generations=int(args.get("generations", 50)))
    return json.dumps(result.to_dict(), ensure_ascii=False)


def register(server: Any) -> None:
    from mcp import Tool

    server.register(Tool("opt_gd", "梯度下降求解（f=(x-3)^2）",
        {"type": "object", "properties": {"start": {"type": "array"}, "lr": {"type": "number"}}}, _gd))
    server.register(Tool("opt_knapsack", "0/1 背包动态规划",
        {"type": "object", "properties": {"values": {"type": "array"}, "weights": {"type": "array"}, "capacity": {"type": "integer"}}}, _knapsack))
    server.register(Tool("opt_ga", "遗传算法最大化 ones",
        {"type": "object", "properties": {"length": {"type": "integer"}, "generations": {"type": "integer"}}}, _ga))
