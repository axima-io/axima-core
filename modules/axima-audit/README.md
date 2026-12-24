<div align="center"><img src="https://raw.githubusercontent.com/alanchan-io/Axima/main/assets/axima-logo.png" width="100" alt="Axima"></div>

# axima-audit · 可验证审计链

append-only 事件日志：每条 Agent 行为带 hash 链，篡改或删除都会断链。

## 这是什么 / What is it

**中文**：`axima-audit` 是 roadmap「安全治理 AUDIT」方向的落地。append-only 事件日志——每条事件（who/when/what/result）带 hash 链指向前序，任何篡改内容、删除事件、篡改结果都会被检出。与 `axima-proof`（压缩凭证）不同：proof 证明「压缩数字没被改」，audit 证明「Agent 行为历史没被改」。真实 Agent 行为日志 5 事件实测，查询/快照/验证全过，3 个反向验证（篡改/删除/改结果）都断链。

**English**: Append-only audit log: each Agent action event (who/when/what/result) is hash-chained. Any edit, deletion or result change is detected. Distinct from axima-proof (certifies compression metrics): audit certifies action history. Real log: 5 events, query/snapshot/verify all pass, 3 reverse-verification tests break the chain.

## 如何使用 / How to use

**中文**：

```python
from audit import AuditLog

log = AuditLog()
log.append("agent", "read_file", "compress.py", "2026-12-22T10:00:00Z", "ok")
log.append("guard", "check", "sandbox", "2026-12-22T10:00:01Z", "allowed")
assert log.verify()                    # True
print(log.query(actor="agent"))        # 按 actor 查询
print(log.snapshot())                  # 可验证快照
```

**English**: `append()` adds an event; `verify()` checks chain integrity; `query()` filters; `snapshot()` exports a verifiable snapshot.

## 真正能在 Agent 上使用 / Callable by real Agents

**中文**：已接入真实宿主（集成测试实测通过）：`axima-cli` 的 `audit-snapshot` / `audit-verify` 命令（`discover()` 自动加载）、`axima-mcp` 的 `audit_build` / `audit_verify` 工具（标准 `tools/call`）。

**English**: Integrated with `axima-cli` and `axima-mcp`, verified by `test_integration.py`.

## 能力与边界 / Scope and limits

**中文（诚实）**：hash 链保证「历史不可悄悄篡改」，但不防止「整条日志被替换成另一条合法链」（需要外部锚定如签名/时间戳服务才能防）。本模块提供完整性检测，不提供认证/信任根。

**English (honest)**: Hash chaining detects silent edits, but does not prevent replacing the whole chain with another valid one (needs external anchoring like signatures/timestamping). This provides integrity, not authentication/trust root.

## 单独使用 / Standalone use

**中文**：克隆即可用，零第三方依赖。运行 `python test_audit.py` 与 `python test_integration.py`。

**English**: Clone and use with zero dependencies. Run both test files.

## 与其他 Axima 技术的关系 / Relation

roadmap 安全治理 AUDIT，与 `axima-agent-guard`（执行安全）、`axima-agent-redact`（外发脱敏）、`axima-proof`（凭证）互补。系列总览见 https://github.com/alanchan-io/Axima

## 免费 / Free

Axima 全系列完全免费 / The entire Axima series is free. 纯标准库、零依赖。

## 许可 / License

MIT © 2026 alanchan-io
