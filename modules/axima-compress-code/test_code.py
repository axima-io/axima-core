"""统一测试入口 / Unified test entry point.

运行 axima-compress-code 全部测试，全部通过则打印
``[PASS] axima-compress-code all tests passed``。

语料为真实 Python 源码（本模块 sample.py），数字实时打印。
纯标准库 / Standard library only.
"""

from __future__ import annotations

import os
import re
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from code import Skeleton, compress_code, verify_skeleton

SAMPLE = os.path.join(HERE, "sample.py")


def _load() -> str:
    with open(SAMPLE, "r", encoding="utf-8") as handle:
        return handle.read()


def _original_symbols(source: str) -> list:
    """从真实源码提取 def/class 名 / Extract symbols from real source."""
    names = []
    for line in source.splitlines():
        match = re.match(r"^\s*(?:async\s+def|def|class)\s+([A-Za-z_]\w*)", line)
        if match:
            names.append(match.group(1))
    return names


def test_real_sample_symbols_preserved() -> None:
    """真实源码：所有符号保留 / Real source: all symbols preserved."""
    source = _load()
    original = _original_symbols(source)
    skeleton = compress_code(source)
    assert isinstance(skeleton, Skeleton)
    assert verify_skeleton(skeleton, original), f"符号丢失：{set(original) - set(skeleton.symbols)}"
    print(f"    [INFO] {skeleton.original_lines} -> {len(skeleton.lines)} lines, {len(skeleton.symbols)} symbols")


def test_real_sample_imports_preserved() -> None:
    """依赖保留 / Imports preserved."""
    skeleton = compress_code(_load())
    assert "import os" in skeleton.imports
    assert "from typing import Dict, List" in skeleton.imports


def test_signatures_with_type_annotations_intact() -> None:
    """类型注解签名不被截断 / Type-annotated signatures not truncated."""
    skeleton = compress_code(_load())
    text = skeleton.text
    assert "def get(self, key: str) -> str | None: ..." in text
    assert "def load_config(path: str) -> Dict[str, str]: ..." in text


def test_bodies_replaced() -> None:
    """函数体被 ... 替代 / Bodies replaced with ..."""
    skeleton = compress_code(_load())
    assert "self.data[key] = value" not in skeleton.text
    assert "return self.data.get(key)" not in skeleton.text


def test_reduction_is_real() -> None:
    """压缩比例真实 / Reduction is real."""
    skeleton = compress_code(_load())
    assert 0 < skeleton.reduction < 1
    assert skeleton.to_dict()["reduction"] == skeleton.reduction


def test_verify_rejects_missing_symbol() -> None:
    """反向验证：缺符号应验不过 / Missing symbol must fail."""
    source = _load()
    skeleton = compress_code(source)
    original = _original_symbols(source)
    assert not verify_skeleton(skeleton, original + ["GHOST_SYMBOL"])


def test_deterministic() -> None:
    """确定性 / Deterministic."""
    assert compress_code(_load()).text == compress_code(_load()).text


def main() -> int:
    tests = [
        test_real_sample_symbols_preserved,
        test_real_sample_imports_preserved,
        test_signatures_with_type_annotations_intact,
        test_bodies_replaced,
        test_reduction_is_real,
        test_verify_rejects_missing_symbol,
        test_deterministic,
    ]
    failures = 0
    for fn in tests:
        try:
            fn()
            print(f"[PASS] {fn.__name__}")
        except Exception:
            failures += 1
            print(f"[FAIL] {fn.__name__}")
            traceback.print_exc()
    if failures:
        print(f"[FAIL] axima-compress-code: {failures} test(s) failed")
        return 1
    print("[PASS] axima-compress-code all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
