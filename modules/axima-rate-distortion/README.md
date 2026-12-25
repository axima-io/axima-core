<div align="center"><img src="https://raw.githubusercontent.com/axima-io/.github/main/assets/axima-logo.png" width="100" alt="Axima"></div>

# axima-rate-distortion · 率失真理论下界与经验曲线

用香农率失真下界与穷举码簿验证给压缩「该保多少、最低要多少码率」一个理论标尺，同时用真实 zlib 码率画出经验率失真曲线。

## 这是什么 / What is it

**中文**：参照论文 *What to Keep, What to Forget: A Rate–Distortion View of Memory Compaction in LLMs and Agents*（arXiv:2607.08032）的视角，本模块把「理论界」与「经验曲线」严格分开：`hamming_rd_lower_bound` 计算均匀信源 Hamming 失真下任何编码都不可突破的香农下界 `log2(K) - h2(D) - D*log2(K-1)`；`verify_codebook_bound` 对小块码簿穷举验证（在实测的二元/三元小块组合上违规数为 0）；`rate_distortion_curve` 用 `zlib` 真实压缩字节计算码率与信息单元丢失率。全部数字由运行实测，不虚报。

**English**: Separates Shannon rate-distortion lower bounds (verified by exhaustive codebook enumeration on small alphabets, zero violations) from empirical rate-distortion curves measured with real `zlib` output sizes and unit-loss distortion. Pure standard library.

## 如何使用 / How to use

**中文**：

```python
from rd import hamming_rd_lower_bound, verify_codebook_bound, rate_distortion_curve

# 理论下界（bits/symbol）：二元信源在 D=0.11 失真下所需最低码率
r = hamming_rd_lower_bound(2, 0.11)   # ≈ 0.5（精确值由公式给出）

# 穷举 3^2=9 个源词中所有 3 码字码簿，验证香农下界零违规
check = verify_codebook_bound(alphabet_size=3, source_dim=2, num_codewords=3)
assert check["verified"] and check["violations"] == 0

# 经验曲线：真实 zlib 码率 + 信息单元丢失率
curve = rate_distortion_curve(corpus_lines, budgets=[2, 4, 8])
```

CLI：`python cli.py`（经宿主注册 `rd-bound`）。MCP：`rd_bound_verify` 与 `rd_curve`。

**English**: `verify_codebook_bound(K, n, m)` exhaustively checks all `C(K^n, m)` block codes for the Shannon bound; `rate_distortion_curve(lines, budgets)` computes empirical curves from real compressed sizes.

## 真正能在 Agent 上使用 / Callable by real Agents

**中文**：已接入真实宿主（集成测试实测通过）：`axima-cli` 的 `rd-bound` 命令（`discover()` 自动加载）与 `axima-mcp` 的 `rd_bound_verify`、`rd_curve` 工具（标准 `tools/call`）。

**English**: Integrated with `axima-cli` and `axima-mcp`, verified by `test_integration.py`.

## 能力与边界 / Scope and limits

**中文**：率失真下界针对「均匀独立信源 + Hamming 失真」的数学模型成立；经验曲线用的是单元丢失率与 zlib 码率，不等于 LLM 语义保真度，也不直接对照香农下界。超过 `limit` 的穷举会如实标记 `truncated: true`。

**English**: Bounds assume i.i.d. uniform sources under Hamming distortion. Empirical curves measure zlib size and exact unit loss, not LLM semantic equivalence. Truncated enumeration is reported honestly.

## 单独使用 / Standalone use

**中文**：克隆即可用，零第三方依赖。`sample_corpus.txt` 为随附测试语料。运行 `python test_rd.py` 与 `python test_integration.py`。

**English**: Clone and use with zero dependencies. Run both test files.

## 与其他 Axima 技术的关系 / Relation

为 `axima-compress-quality`（贪心覆盖保真度）与 `axima-benchmark`（测量）补上「理论下界」视角，与 `axima-verify` 的穷举验证思路一致。系列总览见 https://github.com/alanchan-io/Axima

## 免费 / Free

Axima 全系列完全免费 / The entire Axima series is free. 纯标准库、零依赖。

## 许可 / License

MIT © 2026 alanchan-io
