<div align="center"><img src="https://raw.githubusercontent.com/alanchan-io/Axima/main/assets/axima-logo.png" width="100" alt="Axima"></div>

# axima-standard · 可验证压缩标准

给「可验证压缩」一把统一的尺子：契约、评分规范、兼容性检查、合规证书。

## 这是什么 / What is it

**中文**：`axima-standard` 是 Axima 的核心技术标准模块（方向四：护城河）。它把散落在各压缩实现里的「可验证」主张标准化：

- **可验证契约 `Contract`**：规定压缩结果与验证报告必须暴露的字段、最低覆盖率；内置契约 `AXIMA_COMPRESS_V1` 与 `axima-compress` 对齐。
- **评分规范 `ScoreSpec`**：统一覆盖率公式 `kept / (kept + dropped)` 与 A/B/C/D 分级，避免各家自说自话。
- **兼容性检查 `check_result()` / `check_determinism()`**：按契约逐项检查结果字段、覆盖率范围、布尔标志、凭证可序列化与确定性。
- **合规证书 `Certificate`**：`issue_certificate()` 按评分规范颁奖状，结果含等级、覆盖率、是否达标。

本模块纯标准库、零依赖，通过 duck typing 契约与具体实现解耦。

**English**: `axima-standard` turns the "verifiable" claim into a measurable standard: a `Contract` (required fields + minimum coverage), a `ScoreSpec` (unified coverage formula + A/B/C/D grades), compatibility checks (`check_result`, `check_determinism`) and `Certificate`s issued by `issue_certificate()`. Pure standard library, duck-typed and decoupled from implementations.

## 如何使用 / How to use

**中文**：

```python
from standard import check_result, issue_certificate, compute_coverage

# result / report 来自任意 Axima 压缩实现（需满足契约字段）
report = check_result(result, verification_report)
print(report.passed)  # 是否合规

cert = issue_certificate(result)
print(cert.grade, cert.coverage)  # A/B/C/D 与覆盖率

print(compute_coverage(8, 2))  # 0.8
```

**English**: Feed any contract-conforming result/report pair into `check_result()` for a compatibility report; use `issue_certificate()` for a graded certificate; `compute_coverage()` is the canonical formula.

## 标准化意义 / Why standardize

**中文**：护城河不在单个算法，而在「所有人用同一把尺子」。契约让实现可互换，评分规范让宣称可比较，证书让质量可展示——这是 Axima 从工具集走向事实标准的关键一步。

**English**: The moat is not one algorithm but one shared ruler. Contracts make implementations interchangeable, the scoring spec makes claims comparable, and certificates make quality visible — the step from a toolset to a de-facto standard.

## 真正能在 Agent 上使用 / Callable by real Agents

**中文**：已接入真实宿主（集成测试实测通过）：`axima-cli` 的 `std-grade` / `std-cert` 命令（`discover()` 自动加载）、`axima-mcp` 的 `std_grade` / `std_cert` 工具（标准 `tools/call`）。

**English**: Integrated with `axima-cli` (`std-grade` / `std-cert`, auto-discovered) and `axima-mcp` (`std_grade` / `std_cert` tools), verified by `test_integration.py`.

## 免费 / Free

**中文**：Axima 全系列完全免费，不收取任何费用；本模块纯标准库、零依赖。

**English**: The entire Axima series is free; this module is pure standard library with zero dependencies.

## 许可 / License

MIT © 2026 alanchan-io
