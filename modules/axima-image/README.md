# axima-image · 纯标准库图像处理

PPM(P3) 读写、灰度化、反色、箱式模糊。零第三方依赖。

## 这是什么 / What is it

**中文**：`axima-image` 补齐 Axima 的图像层。RGB `Image` 数据结构、P3 ASCII PPM 读写、亮度加权灰度化、反色、3x3 箱式模糊。纯标准库、确定性、可验证。

**English**: `axima-image` provides an RGB image type, P3 PPM I/O, grayscale, invert and box blur with zero third-party deps.

## 如何使用 / How to use

```python
from image import Image, write_ppm, read_ppm, grayscale
img = Image(2, 2, [(255,0,0),(0,255,0),(0,0,255),(255,255,255)])
assert read_ppm(write_ppm(img)).pixels == img.pixels
```

## 边界 / Limits

**中文**：仅 P3 ASCII PPM；无 PNG/JPEG、无命令行预览；适合教学与可复现处理。

**English**: P3 ASCII PPM only; no PNG/JPEG; suited for teaching and reproducible pipelines.

## 免费 / Free

Axima 全系列完全免费。

## 许可 / License

MIT © 2026 alanchan-io
