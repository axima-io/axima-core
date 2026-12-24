"""axima-os 的 axima-cli 插件 / CLI plugin."""

from __future__ import annotations

import json
from typing import Any

from os_core import MemoryAllocator, Process, fcfs, sjf, priority_scheduling, round_robin
from scheduler import AgentTaskScheduler, ContextBudgetAllocator, Task

PROCS = [Process("P1", 0, 5, 2), Process("P2", 2, 3, 1), Process("P3", 4, 2, 3)]
AGENT_TASKS = [
    Task("read"),
    Task("a", depends_on=["read"], cost=9, priority=5),
    Task("b", depends_on=["read"], cost=5, priority=1),
    Task("c", depends_on=["read"], cost=1, priority=3),
    Task("final", depends_on=["a", "b", "c"]),
]


def _cmd_agent_schedule(args) -> int:
    strategy = list(args.extra)[0] if args.extra else "sjf"
    sch = AgentTaskScheduler(strategy)
    plan = sch.schedule(AGENT_TASKS)
    print(json.dumps({**plan.to_dict(), "verified": sch.verify(AGENT_TASKS, plan)},
                     ensure_ascii=False, indent=2))
    return 0


def _cmd_budget(args) -> int:
    b = ContextBudgetAllocator(1000)
    for src, size in [("memory", 200), ("retrieval", 400), ("tools", 300)]:
        b.allocate(src, size)
    print(json.dumps(b.to_dict(), ensure_ascii=False, indent=2))
    return 0


def _cmd_schedule(args) -> int:
    extra = list(args.extra)
    algo = extra[0] if extra else "fcfs"
    fns = {"fcfs": fcfs, "sjf": sjf, "prio": priority_scheduling, "rr": lambda ps: round_robin(ps, 2)}
    if algo not in fns:
        print(json.dumps({"error": f"unknown algorithm: {algo}"}, ensure_ascii=False))
        return 1
    result = fns[algo](PROCS)
    print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
    return 0


def _cmd_memory(args) -> int:
    strategy = list(args.extra)[0] if args.extra else "first"
    m = MemoryAllocator(100, strategy)
    m.allocate(20, "a")
    m.allocate(30, "b")
    m.allocate(15, "c")
    m.free("b")
    print(json.dumps(m.to_dict(), ensure_ascii=False, indent=2))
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
    cli.register(_Command("os-schedule", "进程调度（fcfs/sjf/prio/rr）", _cmd_schedule, "axima-os"))
    cli.register(_Command("os-memory", "内存分配（first/best/worst）", _cmd_memory, "axima-os"))
    cli.register(_Command("os-agent-schedule", "Agent 任务 DAG 调度（策略层）", _cmd_agent_schedule, "axima-os"))
    cli.register(_Command("os-budget", "上下文窗口预算分配", _cmd_budget, "axima-os"))
