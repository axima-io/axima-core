# axima-net · 确定性网络协议基础

长度前缀帧编解码 + CRC32 校验、滑动窗口流量控制。纯标准库。

## 这是什么 / What is it

**中文**：`axima-net` 补齐 Axima 的网络协议层：带 MAGIC + 序号 + 长度 + CRC32 的帧格式，支持粘包/半包流的 `FrameCodec`，以及按序确认的 `SlidingWindow`。所有编解码确定性、完整性可验证。用于教学与可验证传输模拟。

**English**: `axima-net` provides deterministic length-prefixed framing with CRC32 integrity, a stream `FrameCodec` (handles fragmentation), and `SlidingWindow` flow control.

## 如何使用 / How to use

```python
from net import Frame, FrameCodec, verify_frame
f = Frame(1, b"hello")
frames = FrameCodec().feed(f.to_bytes())
assert verify_frame(frames[0]) and frames[0].payload == b"hello"
```

## 边界 / Limits

**中文**：概念/教学级协议模拟，不含真实 socket、拥塞控制或加密；CRC32 只检错非防篡改。

**English**: Conceptual/simulation only — no real sockets, congestion control or encryption; CRC32 detects corruption, not malicious tampering.

## 免费 / Free

Axima 全系列完全免费。

## 许可 / License

MIT © 2026 alanchan-io
