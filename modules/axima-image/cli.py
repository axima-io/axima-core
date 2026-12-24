"""axima-image 的 axima-cli 插件."""
from __future__ import annotations
import json
from image import Image, write_ppm, grayscale

def _cmd_ppm(args) -> int:
    img = Image(2, 2, [(255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 255)])
    print(json.dumps({"ppm": write_ppm(img), "gray_ppm": write_ppm(grayscale(img))}, ensure_ascii=False, indent=2))
    return 0


def register(cli):
    cli.register(__import__("cli").Command("image-ppm", "PPM image demo", _cmd_ppm, "axima-image"))
