# Changelog

## 1.0.0 (2026-12-22)
- 可验证工作流引擎：每步 hash 链凭证（绑定 step id / I/O 状态指纹 / prev hash）。
- 失败倒序补偿回滚，回滚本身也写凭证；原子性验证（context 回到初始）。
- `verify()` 篡改检测（status/payload/prev_hash/删除均检出）；`replay()` 同输入同结果。
- CLI 插件：`wf-run` / `wf-fail` / `wf-verify`（`discover()` 自动加载）。
- MCP 工具：`wf_run` / `wf_fail` / `wf_verify`。
- 10 算法测试 + 4 集成测试全过；真实数据见 REAL_DATA.md。
