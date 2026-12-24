"""统一测试入口 / Unified test entry point.

运行全部测试，全部通过则打印 ``[PASS] axima-diff all tests passed``。

语料为真实 Axima 文本，纯标准库。
"""

from __future__ import annotations

import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from diff import Op, Patch, apply, diff, make_patch, verify_patch, verify_patch_integrity

OLD = """Axima 是可验证的上下文压缩技术栈。
零模型、零成本、多轮不漂移。
CJK 分词为压缩提供中文感知预处理。"""
NEW = """Axima 是可验证的上下文压缩技术栈。
零模型、零成本、多轮不漂移。
BM25 词频检索让命中可解释。
CJK 分词为压缩提供中文感知预处理。"""


def test_real_diff_roundtrip() -> None:
    ops = diff(OLD, NEW)
    assert apply(OLD, ops) == NEW
    assert any(o.kind == "insert" for o in ops)
    print(f"    [INFO] real diff: {len(ops)} ops, roundtrip OK")


def test_minimal_edit_script() -> None:
    """Myers 应给出最少操作（只插一行 = 3 keep + 1 insert）。"""
    ops = diff("a\nb\nc", "a\nx\nc")
    edits = [o for o in ops if o.kind != "keep"]
    assert len(edits) == 2, f"应 2 个编辑（删 b + 插 x），实际 {len(edits)}"


def test_identical_text() -> None:
    ops = diff("hello world", "hello world")
    assert all(o.kind == "keep" for o in ops)
    assert apply("hello world", ops) == "hello world"


def test_empty_to_content() -> None:
    assert apply("", diff("", "a\nb")) == "a\nb"


def test_content_to_empty() -> None:
    assert apply("a\nb", diff("a\nb", "")) == ""


def test_reorder() -> None:
    original = "a\nb\nc"
    target = "c\nb\na"
    assert apply(original, diff(original, target)) == target


def test_patch_verification() -> None:
    patch = make_patch(OLD, NEW)
    assert verify_patch(patch, OLD, NEW)
    assert verify_patch_integrity(patch)
    assert len(patch.commitment) == 64


def test_reverse_tamper_patch_op() -> None:
    """反向验证：篡改 patch 操作验不过。"""
    patch = make_patch(OLD, NEW)
    forged = Patch(patch.base_hash, patch.target_hash, [Op("insert", "evil")] + patch.ops, patch.commitment)
    assert not verify_patch_integrity(forged)
    assert not verify_patch(forged, OLD, NEW)


def test_reverse_wrong_base() -> None:
    patch = make_patch(OLD, NEW)
    assert not verify_patch(patch, "错误原文", NEW)


def test_deterministic() -> None:
    assert diff(OLD, NEW) == diff(OLD, NEW)
    assert make_patch(OLD, NEW).commitment == make_patch(OLD, NEW).commitment


def main() -> int:
    tests = [
        test_real_diff_roundtrip,
        test_minimal_edit_script,
        test_identical_text,
        test_empty_to_content,
        test_content_to_empty,
        test_reorder,
        test_patch_verification,
        test_reverse_tamper_patch_op,
        test_reverse_wrong_base,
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
        print(f"[FAIL] axima-diff: {failures} failed")
        return 1
    print("[PASS] axima-diff all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
