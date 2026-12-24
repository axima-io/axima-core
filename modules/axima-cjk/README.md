<div align="center"><img src="https://raw.githubusercontent.com/alanchan-io/Axima/main/assets/axima-logo.png" width="100" alt="Axima"></div>

# axima-cjk · CJK 分词与压缩优化

中文分词、字符 n-gram、频率统计、CJK 感知切分——复用 Axima「CJK 准确」的核心差异化。

## 这是什么 / What is it

**中文**：`axima-cjk` 是 Axima 系列的核心技术模块，把「CJK 准确」的差异化做成可独立使用的工具。提供词典驱动的正向最大匹配分词、字符 n-gram（适合中文以字为单位）、词频统计、CJK 占比计算与 CJK 感知的文本切分。可被 `axima-agent-flux` 压缩引擎调用，也可独立使用。

**English**: `axima-cjk` is a core technology module of the Axima series, exposing the "CJK-accurate" differentiator as a standalone tool. It provides dictionary-based forward maximum matching segmentation, character n-grams, frequency counts, CJK ratio and CJK-aware text chunking. Callable by `axima-agent-flux` or standalone.

## 如何使用 / How to use

**中文**：

```python
from cjk import segment, ngrams, cjk_ratio, cjk_chunks

tokens = segment("中文分词很有用")       # 词典最大匹配
grams = ngrams("中文分词", 2)           # ['中文', '文分', '分词']
ratio = cjk_ratio("中文ab")             # 0.5
chunks = cjk_chunks("中文分词", 2)      # ['中文', '分词']
```

**English**: Import `segment`, `ngrams`, `cjk_ratio`, `cjk_chunks`. Pass a custom `dictionary=` to `segment()` to override the default.

## 单独使用 / Standalone use

**中文**：克隆本仓库即可使用，零第三方依赖。运行 `python test_cjk.py` 验证。

**English**: Clone this repo; zero third-party dependencies. Run `python test_cjk.py` to verify.

## 与 Flux 的关系 / Relation to Flux

**中文**：`axima-agent-flux` 是可验证压缩引擎（Rust）；本模块提供它所需的 CJK 文本预处理（分词、切分、特征统计），让压缩对中文更准确。两者可组合，也可各自独立使用。

**English**: `axima-agent-flux` is the verifiable compression engine (Rust); this module provides CJK preprocessing (segmentation, chunking, features) so compression is more accurate for Chinese. Composable or standalone.

## 免费 / Free

**中文**：Axima 全系列完全免费，不收取任何费用。

**English**: The entire Axima series is free, with no charges.

## 许可 / License

MIT © 2026 alanchan-io
