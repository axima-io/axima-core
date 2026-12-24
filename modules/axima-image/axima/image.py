"""纯标准库图像处理 / Pure-stdlib image processing (PPM/PGM).

RGB 图像数据结构、PPM 读写、灰度化、反色、箱式模糊。无第三方依赖，
确定性、可验证，适合教学与可复现图像流水线。
RGB image data, PPM I/O, grayscale, invert, box blur. No third-party deps,
deterministic and verifiable.

标准库实现，零重依赖 / Standard library only, no heavy deps.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Tuple


@dataclass
class Image:
    """RGB 图像：宽、高、像素列表 (r,g,b)。"""

    width: int
    height: int
    pixels: List[Tuple[int, int, int]]

    def __post_init__(self) -> None:
        if self.width < 1 or self.height < 1:
            raise ValueError("width/height >= 1")
        if len(self.pixels) != self.width * self.height:
            raise ValueError("pixel count mismatch")

    def get(self, x: int, y: int) -> Tuple[int, int, int]:
        return self.pixels[y * self.width + x]

    def set(self, x: int, y: int, color: Tuple[int, int, int]) -> None:
        self.pixels[y * self.width + x] = color


def write_ppm(img: Image) -> str:
    """序列化为 P3 ASCII PPM / Serialize to P3 ASCII PPM."""
    header = f"P3\n{img.width} {img.height}\n255\n"
    body = "\n".join(f"{r} {g} {b}" for r, g, b in img.pixels)
    return header + body + "\n"


def read_ppm(text: str) -> Image:
    """解析 P3 ASCII PPM / Parse P3 ASCII PPM."""
    tokens = [t for t in text.split() if not t.startswith("#")]
    if not tokens or tokens[0] != "P3":
        raise ValueError("not a P3 PPM")
    w, h, maxval = int(tokens[1]), int(tokens[2]), int(tokens[3])
    if maxval != 255:
        raise ValueError("only maxval=255 supported")
    nums = list(map(int, tokens[4:]))
    if len(nums) != w * h * 3:
        raise ValueError("pixel data length mismatch")
    pixels = [(nums[i], nums[i + 1], nums[i + 2]) for i in range(0, len(nums), 3)]
    return Image(w, h, pixels)


def grayscale(img: Image) -> Image:
    """亮度加权灰度化 / Luminance-weighted grayscale."""
    px = []
    for r, g, b in img.pixels:
        v = int(round(0.299 * r + 0.587 * g + 0.114 * b))
        px.append((v, v, v))
    return Image(img.width, img.height, px)


def invert(img: Image) -> Image:
    """反色 / Invert colors."""
    return Image(img.width, img.height, [(255 - r, 255 - g, 255 - b) for r, g, b in img.pixels])


def box_blur(img: Image, radius: int = 1) -> Image:
    """3x3 邻域箱式模糊 / Box blur over (2r+1)^2 neighborhood."""
    if radius < 0:
        raise ValueError("radius >= 0")
    out: List[Tuple[int, int, int]] = []
    for y in range(img.height):
        for x in range(img.width):
            acc = [0, 0, 0]
            cnt = 0
            for dy in range(-radius, radius + 1):
                for dx in range(-radius, radius + 1):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < img.width and 0 <= ny < img.height:
                        r, g, b = img.get(nx, ny)
                        acc[0] += r; acc[1] += g; acc[2] += b
                        cnt += 1
            out.append(tuple(v // cnt for v in acc))
    return Image(img.width, img.height, out)
