# axima-cron · 时间调度与可验证时间戳

Cron 解析与下次触发、可验证时间戳、UTC 偏移。纯标准库。

## 这是什么 / What is it

**中文**：`axima-cron` 补齐 Axima 的时间/调度层。5 字段 Cron 解析（支持 `*` `,` `-` `/n`）、`next_after` 下次触发计算、`Timestamp` 哈希承诺绑定载荷、`utc_offset` 时区。确定性、可验证。

**English**: `axima-cron` provides 5-field cron parsing and next-run calculation, hash-committed timestamps and fixed UTC offsets.

## 如何使用 / How to use

```python
from cron import cr_next, Timestamp
print(cr_next("0 9 * * *", "2026-01-01T10:00:00+00:00"))
ts = Timestamp.now({"job": "backup"})
assert ts.verify({"job": "backup"})
```

## 边界 / Limits

**中文**：分钟粒度 cron，不含秒字段/特殊宏（@daily）/夏令时；时间戳承诺依赖时钟可信，非第三方 TSA。

**English**: Minute-granularity cron; no seconds/macros/DST; timestamp commitment assumes a trusted clock, not a third-party TSA.

## 免费 / Free

Axima 全系列完全免费。

## 许可 / License

MIT © 2026 alanchan-io
