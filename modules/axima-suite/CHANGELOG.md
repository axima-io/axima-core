# Changelog

## 1.0.0 (2026-12-22)
- 端到端可复现基准：固定真实语料 → 真实调用 7 个压缩模块 → 明示口径计分 → 两次确定性校验 → 整轮 hash 承诺。
- 三轨评分（text / structure / lossless），每条结果带 `score_kind`，只同口径排序，跨轨不比较。
- `verify()` 复算承诺 + 反向验证（篡改分数/语料指纹即失败）；`reproduce()` 可复现。
- CLI 插件：`suite-run` / `suite-verify` / `suite-reproduce`（`discover()` 自动加载）。
- MCP 工具：`suite_run` / `suite_verify` / `suite_reproduce`。
- 9 算法测试 + 4 集成测试全过；真实数据见 REAL_DATA.md。
