<div align="center"><img src="https://raw.githubusercontent.com/alanchan-io/Axima/main/assets/axima-logo.png" width="100" alt="Axima"></div>

# axima-workflow · 可验证工作流引擎

每一步执行后产生 hash 链凭证（绑定步骤 id、输入/输出状态指纹、上一条凭证 hash），失败时倒序调用补偿函数原子回滚（回滚也写凭证）。整条链可 verify（篡改即断链）、可 replay（同输入同结果）。

> 实测数据见 [REAL_DATA.md](REAL_DATA.md)：成功 3 凭证、失败 5 凭证含 2 次回滚、上下文原子恢复、4 种篡改全部检出，真实运行得出。

## 这是什么 / What is it

**中文**：这是 Axima 的**可验证执行层**。与同系列明确分工：
- `axima-agent-flow`：顺序执行 + 检查点 + 断点续跑，**无凭证、无回滚**（失败只标 failed 停止）。
- `axima-agent-plan`：DAG 拓扑排序，不执行。
- `axima-os/scheduler`：策略选步 + 上下文预算，不管凭证。
- `axima-proof` / `axima-audit`：分别证明压缩数字、Agent 行为历史未被改。
- **本模块**：证明「工作流每一步的执行与回滚不可篡改」，补原子性 + 可验证缺口。

核心机制：每步一条 receipt（status=done/failed/rolled_back...），hash 链串联；任一步失败则对已完成步骤倒序 `compensate`，上下文回到初始。

**English**: A verifiable execution layer. Each step emits a hash-chained receipt (binding step id, I/O state fingerprints, prev hash). On failure it rolls back completed steps in reverse via `compensate` (rollback also emits receipts). Distinct from axima-agent-flow (checkpoints, no receipts/rollback), plan (DAG sorting), os (scheduling), proof/audit (other evidence domains).

## 如何使用 / How to use

**中文**：

```python
import workflow as wf

w = (wf.Workflow("release")
     .add("build", lambda c: c.update({"built": True}), lambda c: c.pop("built", None))
     .add("publish", lambda c: c.update({"published": True}), lambda c: c.pop("published", None)))

ok = w.run({})                      # 成功：每步 done 凭证
bad = w.run({}, fail_at="publish")  # 注入失败：done→failed→rolled_back，context 回到 {}
print(wf.verify(bad))               # True：链完整
print(wf.verify(wf.tamper(bad, 0, "failed")))  # False：篡改被检出
```

内置示例 `wf.demo_workflow()`（build→verify→publish）。测试：`python test_workflow.py` 与 `python test_integration.py`。

**English**: See code above; all deterministic and verifiable.

## 真正能在 Agent 上使用 / Callable by real Agents

**中文**：已接入真实宿主（集成测试实测通过）：`axima-cli` 的 `wf-run` / `wf-fail` / `wf-verify`（`discover()` 自动加载）、`axima-mcp` 的 `wf_run` / `wf_fail` / `wf_verify`（标准 `tools/call`，handler 返回 JSON 字符串）。

**English**: Integrated with `axima-cli` and `axima-mcp`, verified by `test_integration.py`.

## 能力与边界 / Scope and limits

**中文（诚实）**：内存态轻量引擎，补偿函数由调用方提供（框架保证「调用并记为凭证」，不保证补偿语义正确）；状态指纹只覆盖可序列化上下文，函数副作用（网络/文件）不在内；hash 链保证凭证不可篡改与顺序可追溯，不保证步骤逻辑正确。

**English (honest)**: In-memory; compensation semantics are the caller's responsibility. Fingerprint covers serializable context only, not external side effects. Hash chain guarantees receipt integrity/order, not step correctness.

## 单独使用 / Standalone use

**中文**：纯标准库、零第三方依赖；无兄弟模块硬依赖。运行两个测试文件即可。

**English**: Standard library only, no sibling dependencies. Run both test files.

## 与其他 Axima 技术的关系 / Relation

可验证执行层，与 flow（编排）、plan（规划）、os（调度）、proof/audit（证据）互补。系列总览见 https://github.com/alanchan-io/Axima

## 免费 / Free

Axima 全系列完全免费 / The entire Axima series is free. 纯标准库、零依赖。

## 许可 / License

MIT © 2026 alanchan-io
