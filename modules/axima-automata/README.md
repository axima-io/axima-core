<div align="center"><img src="https://raw.githubusercontent.com/alanchan-io/Axima/main/assets/axima-logo.png" width="100" alt="Axima"></div>

# axima-automata · 自动机引擎

DFA / NFA / 子集构造 / 最小化——计算理论最底层，纯标准库自研，反向支撑 compiler。

> 实测数据见 [REAL_DATA.md](REAL_DATA.md)：NFA→DFA→最小化三重等价、ε-NFA、compiler lexer 验证，全部真实运行得出。

## 这是什么 / What is it

**中文**：`axima-automata` 系更低层嘅方向——计算理论最底层。纯标准库实现：
- **DFA**：确定性有限自动机，接受/拒绝字符串
- **NFA**：非确定性有限自动机，ε-闭包 + 多路径模拟
- **子集构造**：NFA → DFA
- **DFA 最小化**：划分细化

可验证：NFA→DFA→最小化对 5 个目标字符串 × 5 个测试串全部等价（见 REAL_DATA.md）。反向支撑 `axima-compiler` 嘅 lexer（验证 def/class/return 关键字识别）。

**English**: Automata engine: DFA/NFA, epsilon-closure, subset construction, DFA minimization. Verifiable: NFA→DFA→minimization equivalent on all test strings. Supports axima-compiler's lexer. Standard library only.

## 如何使用 / How to use

**中文**：

```python
from automata import nfa_for_literal, minimize

nfa = nfa_for_literal("abac")
dfa = nfa.to_dfa()          # 子集构造
mini = minimize(dfa)        # 最小化
assert nfa.accepts("abac") == dfa.accepts("abac") == mini.accepts("abac")
```

**English**: See code above; all deterministic and verifiable.

## 真正能在 Agent 上使用 / Callable by real Agents

**中文**：已接入真实宿主（集成测试实测通过）：`axima-cli` 的 `auto-match` 命令（`discover()` 自动加载）、`axima-mcp` 的 `auto_match` 工具（标准 `tools/call`）。

**English**: Integrated with `axima-cli` and `axima-mcp`, verified by `test_integration.py`.

## 能力与边界 / Scope and limits

**中文（诚实）**：只实现**有限自动机**（DFA/NFA），唔系下推自动机/图灵机；`nfa_for_literal` 只处理字面量字符串，唔系完整正则（无 `*`/`+`/`|`/字符类），要做完整正则引擎需更多工作。价值系计算理论核心嘅可验证实现。

**English (honest)**: Finite automata only (no pushdown/Turing); `nfa_for_literal` handles literal strings, not full regex (no `*`/`+`/`|`). Value = verifiable automata theory core.

## 单独使用 / Standalone use

**中文**：克隆即可用，零第三方依赖。运行 `python test_automata.py` 与 `python test_integration.py`。

**English**: Clone and use with zero dependencies. Run both test files.

## 与其他 Axima 技术的关系 / Relation

更低层嘅计算理论基础，反向支撑 `axima-compiler`（lexer），与 `axima-ds`（数据结构）、`axima-opt`（算法）同属基础层。系列总览见 https://github.com/alanchan-io/Axima

## 免费 / Free

Axima 全系列完全免费 / The entire Axima series is free. 纯标准库、零依赖。

## 许可 / License

MIT © 2026 alanchan-io
