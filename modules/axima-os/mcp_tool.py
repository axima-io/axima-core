"""axima-os 的 MCP 工具 / MCP tools. handler 返回 JSON 字符串。"""

from __future__ import annotations

import json
from typing import Any

from os_core import MemoryAllocator, Process, fcfs, sjf, priority_scheduling, round_robin
from scheduler import AgentTaskScheduler, ContextBudgetAllocator, Task


def _schedule(args: dict) -> str:
    algo = args.get("algorithm", "fcfs")
    procs = [Process(p["pid"], p["arrival"], p["burst"], p.get("priority", 0))
             for p in (args.get("processes") or [])]
    if not procs:
        procs = [Process("P1", 0, 5), Process("P2", 2, 3)]
    fns = {"fcfs": fcfs, "sjf": sjf, "prio": priority_scheduling, "rr": lambda ps: round_robin(ps, 2)}
    if algo not in fns:
        return json.dumps({"error": f"unknown: {algo}"})
    return json.dumps(fns[algo](procs).to_dict())


def _memory(args: dict) -> str:
    strategy = args.get("strategy", "first")
    total = int(args.get("total", 100))
    m = MemoryAllocator(total, strategy)
    for alloc in args.get("allocations") or [{"size": 20, "owner": "a"}]:
        m.allocate(int(alloc["size"]), alloc["owner"])
    return json.dumps(m.to_dict())


def _agent_schedule(args: dict) -> str:
    strategy = args.get("strategy", "sjf")
    tasks = [Task.from_dict(t) for t in (args.get("tasks") or [])]
    if not tasks:
        tasks = [Task("read"), Task("a", ["read"], 9, 5), Task("b", ["read"], 5, 1),
                 Task("c", ["read"], 1, 3), Task("final", ["a", "b", "c"])]
    sch = AgentTaskScheduler(strategy)
    plan = sch.schedule(tasks)
    return json.dumps({**plan.to_dict(), "verified": sch.verify(tasks, plan)}, ensure_ascii=False)


def _budget(args: dict) -> str:
    b = ContextBudgetAllocator(int(args.get("window", 1000)))
    for alloc in args.get("allocations") or [{"source": "memory", "size": 200}]:
        b.allocate(alloc["source"], int(alloc["size"]))
    return json.dumps(b.to_dict(), ensure_ascii=False)


def register(server: Any) -> None:
    from mcp import Tool

    server.register(Tool("os_schedule", "进程调度模拟",
        {"type": "object", "properties": {"algorithm": {"type": "string"}, "processes": {"type": "array"}}}, _schedule))
    server.register(Tool("os_memory", "内存分配模拟（含不变量检查）",
        {"type": "object", "properties": {"strategy": {"type": "string"}, "total": {"type": "integer"}, "allocations": {"type": "array"}}}, _memory))
    server.register(Tool("os_agent_schedule", "Agent 任务 DAG 调度（策略层，依赖约束）",
        {"type": "object", "properties": {"strategy": {"type": "string"}, "tasks": {"type": "array"}}}, _agent_schedule))
    server.register(Tool("os_budget", "上下文窗口预算分配",
        {"type": "object", "properties": {"window": {"type": "integer"}, "allocations": {"type": "array"}}}, _budget))
