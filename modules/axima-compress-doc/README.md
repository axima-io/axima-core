<div align="center"><img src="https://raw.githubusercontent.com/alanchan-io/Axima/main/assets/axima-logo.png" width="100" alt="Axima"></div>

# axima-compress-doc · 结构感知文档压缩

把 Markdown 压成「大纲 + 要点」：保留标题层级、列表项、代码语言标记，丢弃正文。

## 这是什么 / What is it

**中文**：`axima-compress-doc` 是方向一「压缩扩展到万物」的文档适配器。和逐句评分不同，它按**结构**理解文档：保留 `#`~`######` 标题、列表项、代码围栏语言标记；正文段落丢弃。真实样本实测 26→9 行、5 标题全保留，压缩 65%。

**English**: Structure-aware document compression: keeps heading hierarchy, list items and code-fence language; drops prose. Real sample: 26→9 lines, 5 headings preserved, 65% reduction. Standalone or composable.

## 如何使用 / How to use

**中文**：

```python
from doc import compress_doc

outline = compress_doc("# 标题\n正文丢弃\n## 子标题\n- 要点\n")
print(outline.headings)  # ['标题', '子标题']
print(outline.text)      # # 标题 / ## 子标题 / - 要点
print(outline.reduction)
```

**English**: `compress_doc(markdown)` → Outline with `headings` / `bullets` / `text` / `reduction`.

## 真正能在 Agent 上使用 / Callable by real Agents

**中文**：已接入真实宿主（集成测试实测通过）：`axima-cli` 的 `doc-outline` 命令（`discover()` 自动加载）、`axima-mcp` 的 `doc_outline` 工具（标准 `tools/call`）。

**English**: Integrated with `axima-cli` and `axima-mcp`, verified by `test_integration.py`.

## 单独使用 / Standalone use

**中文**：克隆即可用，零第三方依赖。`sample.md` 是真实样本。运行 `python test_doc.py` 与 `python test_integration.py` 验证。

**English**: Clone and use with zero dependencies. Run both test files.

## 与其他 Axima 技术的关系 / Relation

方向一文档适配器，与 `axima-compress`（统一接口）互补。系列总览见 https://github.com/alanchan-io/Axima

## 免费 / Free

Axima 全系列完全免费 / The entire Axima series is free. 纯标准库、零依赖。

## 许可 / License

MIT © 2026 alanchan-io
