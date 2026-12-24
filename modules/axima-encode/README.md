# axima-encode · 底层编解码

Varint(LEB128)、Base32、RLE 游程、位打包。纯标准库、可逆 roundtrip。

## 这是什么 / What is it

**中文**：`axima-encode` 补齐 Axima 的数据表示层。无符号 varint、RFC4648 Base32、游程编码、任意位宽整数打包/解包，全部可逆、确定性、零依赖。

**English**: `axima-encode` provides LEB128 varint, RFC4648 Base32, run-length encoding and bit packing, all reversible and deterministic.

## 如何使用 / How to use

```python
from encode import varint_encode, varint_decode, base32_encode, base32_decode
assert varint_decode(varint_encode(300)) == (300, 2)
assert base32_decode(base32_encode(b"hello")) == b"hello"
```

## 边界 / Limits

**中文**：varint 仅无符号整数；位打包最大 64 位宽。

**English**: Varint for unsigned ints only; bit width limited to 1..64.

## 免费 / Free

Axima 全系列完全免费。

## 许可 / License

MIT © 2026 alanchan-io
