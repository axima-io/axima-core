<div align="center"><img src="https://raw.githubusercontent.com/alanchan-io/Axima/main/assets/axima-logo.png" width="100" alt="Axima"></div>

# axima-os · 操作系统核心 + Agent 调度

进程调度 + 内存分配 + **Agent 任务调度策略层**——计算机三大基础系统最后一块，纯标准库自研。

> 实测数据见 [REAL_DATA.md](REAL_DATA.md)：51 任务真实 DAG 调度、三种策略顺序、上下文预算分配，全部真实运行得出。

## 这是什么 / What is it

**中文**：`axima-os` 补上计算机三大基础系统（编译/数据库/OS）最后一块，并**升级为可驱动 Agent 执行的调度策略层**。纯标准库实现：
- **进程调度**：FCFS / SJF / 优先级 / 轮转（RR），输出等待时间/周转时间
- **内存分配**：首次/最佳/最坏适应 + 碎片整理
- **Agent 任务调度（升级）**：同 `axima-agent-plan`（DAG 就绪）、`axima-agent-flow`（执行+检查点）组合而非重复——plan 决定边啲就绪，os 决定就绪中按策略选边个，flow 负责执行。`AgentTaskScheduler` 支持 FCFS/SJF/优先级，只从「依赖已满足」嘅任务中选，保证拓扑约束；`ContextBudgetAllocator` 把内存分配映射为上下文窗口预算分配

可验证：调度对照 textbook 例子（SJF 顺序 P1→P3→P2 不同于 FCFS）、内存不变量（无重叠/总量守恒）、**51 任务真实工作流 DAG 三策略全满足依赖约束**（见 REAL_DATA.md）。

**English**: OS core simulation: process scheduling (FCFS/SJF/priority/RR) with waiting/turnaround times, and memory allocation (first/best/worst fit + coalescing). Verifiable: scheduling matches textbook examples, memory satisfies invariants (no overlap, total conserved).

## 如何使用 / How to use

**中文**：

```python
from os_core import Process, fcfs, sjf, MemoryAllocator

ps = [Process("P1", 0, 5), Process("P2", 2, 3), Process("P3", 4, 2)]
print(fcfs(ps).order)  # ['P1', 'P2', 'P3']
print(sjf(ps).order)   # ['P1', 'P3', 'P2']

m = MemoryAllocator(100, "best")
m.allocate(20, "a")
m.free("a")
assert m.check_invariants()
```

**English**: See code above; all algorithms deterministic and verifiable.

## 真正能在 Agent 上使用 / Callable by real Agents

**中文**：已接入真实宿主（集成测试实测通过）：`axima-cli` 的 `os-schedule` / `os-memory` / `os-agent-schedule` / `os-budget` 命令（`discover()` 自动加载）、`axima-mcp` 的 `os_schedule` / `os_memory` / `os_agent_schedule` / `os_budget` 工具（标准 `tools/call`）。而且**真正接到 Agent 工作流跑过**：`test_real_workflow.py` 用本轮 16 个模块嘅 51 个真实任务跑调度，非 toy 数据。

**English**: Integrated with `axima-cli` (4 commands) and `axima-mcp` (4 tools). Also tested on a real 51-task workflow from 16 actual modules (`test_real_workflow.py`), not toy data.

## 能力与边界 / Scope and limits

**中文（诚实）**：呢个系 OS **核心概念模拟器**，唔系真操作系统——无抢占式调度、无虚拟内存/分页、无真实并发/中断、无系统调用。调度系非抢占式（RR 除外），内存分配系连续分配（无分页）。价值系 OS 原理嘅可验证实现。

**English (honest)**: OS concept simulator, not a real OS — no preemptive scheduling, virtual memory/paging, real concurrency, interrupts or syscalls. Scheduling is non-preemptive (except RR), memory is contiguous allocation. Value = verifiable OS principles.

## 单独使用 / Standalone use

**中文**：克隆即可用，零第三方依赖。运行 `python test_os.py` 与 `python test_integration.py`。注意核心文件名 `os_core.py`（避免与 Python 内置 `os` 冲突）。

**English**: Clone and use with zero dependencies. Run both test files. Core file is `os_core.py` to avoid clashing with Python's built-in `os`.

## 与其他 Axima 技术的关系 / Relation

计算机三大基础系统最后一块，与 `axima-compiler`（编译原理）、`axima-db`（数据库）组成完整基础系统层。系列总览见 https://github.com/alanchan-io/Axima

## 免费 / Free

Axima 全系列完全免费 / The entire Axima series is free. 纯标准库、零依赖。

## 许可 / License

MIT © 2026 alanchan-io
