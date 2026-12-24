# Changelog

## 1.0.0 (2026-12-22)
- 通用跨实现等价性差分引擎 `verify_equivalence()`：区分 equal / punctuation_only / mismatch，产出带 hash 承诺的报告 + `verify()` + `tamper()` 反向验证。
- 内置真实用例：axima-agent-flux Rust 核心 vs Python fallback，实测严格一致率 0.0、实质分歧 4 项，证伪「核心算法一致」声明（根因定位到源码）。
- 自包含 `flux_snapshot.json`，clone 即跑、零兄弟依赖、纯标准库。
- CLI 插件：verify-diff / verify-check；MCP 工具：verify_diff / verify_check / verify_generic。
- 7 算法 + 4 集成测试全过；真实数据见 REAL_DATA.md。
