# axima-parse · 解析器组合子

literal/digits/seq/alt/many/between 组合递归下降解析器。纯标准库。

## 这是什么 / What is it

**中文**：`axima-parse` 补齐 Axima 的通用解析层（与 `axima-compiler` 的表达式编译互补）。用高阶函数组合解析器，每个 `Parser` 接收字符串返回 `(值, 剩余)` 或 `None`。

**English**: `axima-parse` provides composable parser combinators returning `(value, rest)` or `None`.

## 如何使用 / How to use

```python
from parse import literal, digits, seq
p = seq(literal("a"), digits())
assert p.parse("a42!") == (["a", 42], "!")
```

## 边界 / Limits

**中文**：无回溯记忆化（packrat），复杂文法可能指数；无错误位置报告。

**English**: No memoization/packrat; no error position reporting.

## 免费 / Free

Axima 全系列完全免费。

## 许可 / License

MIT © 2026 alanchan-io
