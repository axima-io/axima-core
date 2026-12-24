<div align="center"><img src="https://raw.githubusercontent.com/alanchan-io/Axima/main/assets/axima-logo.png" width="100" alt="Axima"></div>

# axima-compress-code · 符号感知代码压缩

把代码压成「骨架」——保留 import、函数/类签名、docstring，函数体用 `...` 替代。

## 这是什么 / What is it

**中文**：`axima-compress-code` 是方向一「压缩扩展到万物」的代码库适配器。和逐行评分删注释不同，它按**符号**理解代码：保留 import 依赖、def/class 签名（含类型注解）、docstring；函数体用 `...` 代替，输出可直接当模块结构概览。真实样本实测 25→11 行、5 个符号全保留。

**English**: Symbol-aware code compression: keeps imports, def/class signatures (with type annotations) and docstrings; replaces bodies with `...`. Measured on a real sample: 25→11 lines, all 5 symbols preserved. Standalone or composable.

## 如何使用 / How to use

**中文**：

```python
from code import compress_code

source = "class Cache:\n    def get(self, key: str):\n        return self.data.get(key)\n"
skel = compress_code(source)
print(skel.text)       # class Cache: ... / def get(self, key: str): ...
print(skel.symbols)    # ['Cache', 'get']
print(skel.reduction)  # 压缩比例
```

**English**: `compress_code(source)` → Skeleton with `text` / `symbols` / `imports` / `reduction`.

## 真正能在 Agent 上使用 / Callable by real Agents

**中文**：已接入两个真实宿主（集成测试实测通过）：`axima-cli` 的 `code-skeleton` 命令（`discover()` 自动加载）、`axima-mcp` 的 `code_skeleton` 工具（标准 `tools/call`）。

**English**: Integrated with `axima-cli` (discoverable command) and `axima-mcp` (`code_skeleton` tool), verified by `test_integration.py`.

## 单独使用 / Standalone use

**中文**：克隆即可用，零第三方依赖。`sample.py` 是真实样本。运行 `python test_code.py` 与 `python test_integration.py` 验证。

**English**: Clone and use with zero dependencies. Run both test files.

## 与其他 Axima 技术的关系 / Relation

方向一代码库适配器，与 `axima-compress`（统一接口）、`axima-agent-map`（代码理解）互补。系列总览见 https://github.com/alanchan-io/Axima

## 免费 / Free

Axima 全系列完全免费 / The entire Axima series is free. 纯标准库、零依赖。

## 许可 / License

MIT © 2026 alanchan-io
