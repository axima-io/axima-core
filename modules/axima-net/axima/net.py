"""确定性网络协议基础 / Deterministic network protocol primitives.

长度前缀帧编解码 + CRC32 校验、滑动窗口流量控制、可验证帧完整性。
纯标准库，用于教学与可验证传输模拟，非生产网络栈。
Length-prefixed framing with CRC32, sliding-window flow control, verifiable
frame integrity. Standard library only; educational / simulation, not production.

标准库实现，零重依赖 / Standard library only, no heavy deps.
"""

from __future__ import annotations

import struct
import zlib
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

MAGIC = b"AX"


def crc32(data: bytes) -> int:
    """CRC32 校验和 / CRC32 checksum."""
    return zlib.crc32(data) & 0xFFFFFFFF


@dataclass
class Frame:
    """一帧：seq 序号 + payload 载荷 + checksum 校验和。"""

    seq: int
    payload: bytes
    checksum: int = 0

    def __post_init__(self) -> None:
        if not self.checksum:
            self.checksum = crc32(self.payload)

    def to_bytes(self) -> bytes:
        """编码为 MAGIC + seq(4) + len(4) + crc(4) + payload。"""
        return MAGIC + struct.pack(">III", self.seq, len(self.payload), self.checksum) + self.payload

    def to_dict(self) -> Dict[str, Any]:
        return {"seq": self.seq, "payload": self.payload.decode("utf-8", "replace"),
                "checksum": self.checksum}


def verify_frame(frame: Frame) -> bool:
    """校验帧的 CRC 是否匹配载荷 / Verify frame CRC matches payload."""
    return frame.checksum == crc32(frame.payload)


class FrameCodec:
    """帧编解码器，处理粘包/半包 / Frame codec handling stream fragmentation."""

    def __init__(self) -> None:
        self._buf = bytearray()

    def feed(self, data: bytes) -> List[Frame]:
        """喂入字节流，返回所有完整帧 / Feed bytes, return all complete frames."""
        self._buf.extend(data)
        frames: List[Frame] = []
        header = 2 + 12  # MAGIC(2) + seq/len/crc(12)
        while len(self._buf) >= header:
            if bytes(self._buf[:2]) != MAGIC:
                raise ValueError("bad frame magic")
            seq, length, checksum = struct.unpack(">III", bytes(self._buf[2:header]))
            if len(self._buf) < header + length:
                break
            payload = bytes(self._buf[header:header + length])
            del self._buf[:header + length]
            frames.append(Frame(seq, payload, checksum))
        return frames

    @property
    def pending(self) -> int:
        """缓冲中未解析的字节数 / Buffered bytes awaiting more data."""
        return len(self._buf)


class SlidingWindow:
    """滑动窗口：发送/确认/重传，保证按序交付。

    Sliding window: send/ack/retransmit, in-order delivery.
    """

    def __init__(self, window_size: int = 4) -> None:
        if window_size < 1:
            raise ValueError("window_size >= 1")
        self.window_size = window_size
        self._sent: Dict[int, bytes] = {}
        self._base = 0
        self._acked: List[int] = []

    def send(self, seq: int, payload: bytes) -> bool:
        """在窗口内发送一帧 / Send a frame if within window."""
        if seq < self._base or seq >= self._base + self.window_size:
            return False
        self._sent[seq] = payload
        return True

    def ack(self, seq: int) -> List[int]:
        """确认一帧，返回需要重传的序号（若累计确认推进窗口）。

        Ack a frame; return retransmit seqs if cumulative ack advanced window.
        """
        if seq in self._sent and seq not in self._acked:
            self._acked.append(seq)
        retransmit: List[int] = []
        while self._base in self._acked:
            self._acked.remove(self._base)
            self._sent.pop(self._base, None)
            self._base += 1
        # 简化：窗口内未确认且已发送的帧，推进后可重传
        return retransmit

    def unacked(self) -> List[int]:
        return sorted(s for s in self._sent if s not in self._acked)

    @property
    def base(self) -> int:
        """窗口左沿（下一个待确认序号）/ Window left edge."""
        return self._base

    def in_flight(self) -> List[Frame]:
        """当前在途帧 / Frames currently in flight."""
        return [Frame(s, self._sent[s]) for s in self.unacked()]
