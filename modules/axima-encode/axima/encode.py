"""通用编解码 / Low-level encoding primitives.

Varint（LEB128）、Base32（RFC4648）、RLE 游程编码、位打包。全部纯标准库、
可逆 roundtrip、确定性。
Varint (LEB128), Base32 (RFC4648), run-length encoding, bit packing. All
reversible, deterministic, standard library only.

标准库实现，零重依赖 / Standard library only, no heavy deps.
"""

from __future__ import annotations

_ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567"


def varint_encode(n: int) -> bytes:
    """LEB128 无符号变长整数编码 / Encode unsigned varint."""
    if n < 0:
        raise ValueError("varint requires non-negative int")
    out = bytearray()
    while True:
        byte = n & 0x7F
        n >>= 7
        if n:
            out.append(byte | 0x80)
        else:
            out.append(byte)
            return bytes(out)


def varint_decode(data: bytes) -> Tuple[int, int]:
    """解码 varint，返回 (值, 消耗字节数) / Decode; return (value, bytes used)."""
    result = 0
    shift = 0
    for i, byte in enumerate(data):
        result |= (byte & 0x7F) << shift
        if not (byte & 0x80):
            return result, i + 1
        shift += 7
    raise ValueError("truncated varint")


def base32_encode(data: bytes) -> str:
    """Base32 编码（无填充）/ Base32 encode (no padding)."""
    bits = "".join(f"{b:08b}" for b in data)
    chunks = [bits[i:i + 5] for i in range(0, len(bits), 5)]
    return "".join(_ALPHABET[int(c.ljust(5, "0"), 2)] for c in chunks)


def base32_decode(text: str) -> bytes:
    """Base32 解码 / Base32 decode."""
    bits = "".join(f"{_ALPHABET.index(c.upper()):05b}" for c in text if c != "=")
    full = bits[:len(bits) // 8 * 8]
    return bytes(int(full[i:i + 8], 2) for i in range(0, len(full), 8))


def rle_encode(data: bytes) -> List[Tuple[int, int]]:
    """游程编码：返回 (字节值, 连续次数) 列表 / Run-length encode."""
    out: List[Tuple[int, int]] = []
    for b in data:
        if out and out[-1][0] == b:
            out[-1] = (b, out[-1][1] + 1)
        else:
            out.append((b, 1))
    return out


def rle_decode(runs: List[Tuple[int, int]]) -> bytes:
    """游程解码 / Run-length decode."""
    out = bytearray()
    for b, count in runs:
        if count < 0:
            raise ValueError("negative run length")
        out.extend([b] * count)
    return bytes(out)


def bit_pack(values: List[int], width: int) -> bytes:
    """把若干 width 位整数打包成字节流 / Pack width-bit integers into bytes."""
    if width < 1 or width > 64:
        raise ValueError("width must be 1..64")
    bits = "".join(f"{v:0{width}b}"[-width:] for v in values)
    bits += "0" * ((-len(bits)) % 8)
    return bytes(int(bits[i:i + 8], 2) for i in range(0, len(bits), 8))


def bit_unpack(data: bytes, width: int, count: int) -> List[int]:
    """从字节流解出 count 个 width 位整数 / Unpack count width-bit integers."""
    bits = "".join(f"{b:08b}" for b in data)
    return [int(bits[i * width:(i + 1) * width], 2) for i in range(count)]
