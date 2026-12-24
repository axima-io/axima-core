<div align="center"><img src="https://raw.githubusercontent.com/alanchan-io/Axima/main/assets/axima-logo.png" width="100" alt="Axima"></div>

# axima-compiler · 表达式编译器

词法分析 → Pratt 解析 → AST → 字节码 → 栈式 VM——跳出 AI 嘅编译原理核心，纯标准库自研。

## 这是什么 / What is it

**中文**：`axima-compiler` 系跳出 AI 嘅计算机核心方向（编译原理）。完整编译管线：词法分析（tokenize）→ Pratt 解析（优先级）→ AST → 字节码生成 → 栈式 VM 执行。支持算术（+ - * / % ^）、比较、逻辑（&& || !）、变量、括号。**三重可验证**：同一表达式用 AST 解释器、字节码 VM、Python eval 三种方式求值，16 个表达式结果全部一致——数字真实可复算。

**English**: Full compiler pipeline: lexer → Pratt parser → AST → bytecode → stack VM. Supports arithmetic, comparison, logic, variables, parentheses. Triple-verifiable: AST interpreter, bytecode VM and Python eval agree on 16 expressions. Standard library only.

## 如何使用 / How to use

**中文**：

```python
from compiler import parse, compile_to_bytecode, compile_and_run, verify

ast = parse("1+2*3")
code = compile_to_bytecode(ast)
result = compile_and_run("x*2+1", {"x": 10})  # 21
assert verify("1+2*3==7")                      # AST == VM == Python eval
```

**English**: See code above; `verify(expr, env)` checks three evaluation paths agree.

## 真正能在 Agent 上使用 / Callable by real Agents

**中文**：已接入真实宿主（集成测试实测通过）：`axima-cli` 的 `compile-run` / `compile-bytecode` 命令（`discover()` 自动加载）、`axima-mcp` 的 `compile_run` / `compile_bytecode` 工具（标准 `tools/call`）。

**English**: Integrated with `axima-cli` and `axima-mcp`, verified by `test_integration.py`.

## 能力与边界 / Scope and limits

**中文（诚实）**：呢个系**表达式编译器**，唔系完整编程语言（无语句、函数、循环、类型系统）；VM 无优化（常量折叠等）。三重验证用 Python eval 做参照，但 `^`/`&&`/`||`/`!` 需转换。系编译原理嘅教学/核心实现，唔系生产级编译器。

**English (honest)**: Expression compiler, not a full language (no statements/functions/loops/types); VM has no optimizations. It's a teaching/core implementation of compiler principles, not production-grade.

## 单独使用 / Standalone use

**中文**：克隆即可用，零第三方依赖。运行 `python test_compiler.py` 与 `python test_integration.py`。

**English**: Clone and use with zero dependencies. Run both test files.

## 与其他 Axima 技术的关系 / Relation

跳出 AI 嘅计算机核心方向（编译原理），与 `axima-ds`（数据结构）、`axima-opt`（算法）组成计算机基础技术层。系列总览见 https://github.com/alanchan-io/Axima

## 免费 / Free

Axima 全系列完全免费 / The entire Axima series is free. 纯标准库、零依赖。

## 许可 / License

MIT © 2026 alanchan-io
