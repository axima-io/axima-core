<div align="center"><img src="https://raw.githubusercontent.com/alanchan-io/Axima/main/assets/axima-logo.png" width="100" alt="Axima"></div>

# axima-compress-data · 类型保真结构化数据压缩

把嵌套 dict/list 压成字段路径，关键字段优先；重建时保持 list 是 list、bool/int/float 不丢类型。

## 这是什么 / What is it

**中文**：`axima-compress-data` 是方向一「压缩扩展到万物」的结构化数据适配器。它修复了旧 `axima-compress.rebuild_structured` 把 list 索引变成 dict 键、类型丢失的真实缺陷：路径段携带容器类型（`d|key` / `l|idx`），重建时恢复真 list。真实配置实测 10 字段展平、budget=10 时类型完全保真。

**English**: Schema-aware data compression with type fidelity. Fixes the real defect where list indices became dict keys: typed paths (`d|key` / `l|idx`) restore real lists and preserve bool/int/float. Real config: 10 fields flattened, full type fidelity at budget=10.

## 如何使用 / How to use

**中文**：

```python
from data import compress_data, rebuild, verify_structure

cfg = {"id": 1, "name": "Axima", "meta": {"tags": ["a", "b"], "enabled": True}}
result = compress_data(cfg, budget=10)
out = rebuild(result)
assert out["meta"]["tags"] == ["a", "b"]   # list 仍是 list
assert verify_structure(result, cfg)
```

**English**: `compress_data(data, budget)` → DataResult; `rebuild()` restores nested dict/list; `verify_structure()` checks values match original and rebuild is faithful.

## 真正能在 Agent 上使用 / Callable by real Agents

**中文**：已接入真实宿主（集成测试实测通过）：`axima-cli` 的 `data-compress` 命令（`discover()` 自动加载）、`axima-mcp` 的 `data_compress` 工具（标准 `tools/call`）。

**English**: Integrated with `axima-cli` and `axima-mcp`, verified by `test_integration.py`.

## 单独使用 / Standalone use

**中文**：克隆即可用，零第三方依赖。运行 `python test_data.py` 与 `python test_integration.py` 验证。

**English**: Clone and use with zero dependencies. Run both test files.

## 与其他 Axima 技术的关系 / Relation

方向一结构化数据适配器，与 `axima-compress`（统一接口）互补。系列总览见 https://github.com/alanchan-io/Axima

## 免费 / Free

Axima 全系列完全免费 / The entire Axima series is free. 纯标准库、零依赖。

## 许可 / License

MIT © 2026 alanchan-io
