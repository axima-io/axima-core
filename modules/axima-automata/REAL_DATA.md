# axima-automata 实测数据 / Measured Data

> 全部数字由本模块真实运行得出，非编造。复现命令在文末。

## 1. NFA → DFA → 最小化 等价性（核心实测）

对每个目标字符串构造 NFA，子集构造转 DFA，再最小化，用 5 个测试串对照精确匹配：

| 目标字符串 | DFA 状态数 | 最小化后状态数 | NFA==DFA==最小化==精确匹配 |
|---|---|---|---|
| `a` | 2 | 2 | True |
| `ab` | 3 | 3 | True |
| `abac` | 5 | 5 | True |
| `hello` | 6 | 6 | True |
| `axima` | 6 | 6 | True |

测试串：`""`、目标本身、目标+"x"、首字符、`xyz` —— 全部 5×5 次对照一致。

说明：字面量 NFA 转出嘅 DFA 已经系最小（无冗余状态），所以最小化后状态数不变——呢个系正确结果，非 bug。

## 2. ε-NFA 子集构造

`a?b`（可选 a 然后 b）嘅 ε-NFA：
- `b` → 接受（ε 从 q0 跳到 q3）
- `ab` → 接受（q0-a→q1-b→q2）
- `aab` → 拒绝
- `a` → 拒绝

子集构造后 DFA 对以上 6 个串（含空串、`x`）全部同 NFA 一致。

## 3. 反向支撑 compiler lexer

用 automata 验证 `axima-compiler` lexer 识别嘅关键字 `def` / `class` / `return`：
- 每个关键字：NFA 接受本字、拒绝本字+"x" —— 全部通过

## 4. 测试统计

| 测试文件 | 通过数 |
|---|---|
| test_automata.py | 9/9 |
| test_integration.py | 4/4 |

## 复现命令

```bash
cd axima-automata
python test_automata.py
python test_integration.py
```

所有数据实时打印喺测试输出，可独立复算。
