"""axima-image 算法测试."""
from __future__ import annotations
import os, sys, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from image import Image, write_ppm, read_ppm, grayscale, invert, box_blur


def test_ppm_roundtrip():
    img = Image(2, 2, [(10, 20, 30), (255, 0, 1), (0, 128, 255), (7, 7, 7)])
    assert read_ppm(write_ppm(img)).pixels == img.pixels


def test_grayscale():
    img = Image(1, 1, [(255, 0, 0)])
    r, g, b = grayscale(img).get(0, 0)
    assert r == g == b and 70 <= r <= 80


def test_invert():
    img = Image(1, 1, [(10, 20, 30)])
    assert invert(img).get(0, 0) == (245, 235, 225)


def test_box_blur():
    img = Image(2, 2, [(0, 0, 0), (0, 0, 0), (0, 0, 0), (255, 255, 255)])
    blurred = box_blur(img)
    assert blurred.get(0, 0) == (63, 63, 63)


def test_invalid():
    try: Image(0, 1, []); raise AssertionError("expected ValueError")
    except ValueError: pass


def main():
    tests = [test_ppm_roundtrip, test_grayscale, test_invert, test_box_blur, test_invalid]
    fails = 0
    for fn in tests:
        try: fn(); print(f"[PASS] {fn.__name__}")
        except Exception: fails += 1; print(f"[FAIL] {fn.__name__}"); traceback.print_exc()
    if fails: print(f"[FAIL] axima-image: {fails} failed"); return 1
    print("[PASS] axima-image all tests passed")
    return 0


if __name__ == "__main__": raise SystemExit(main())
