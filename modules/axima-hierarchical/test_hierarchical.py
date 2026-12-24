"""统一测试入口 / Unified test entry point.

运行全部测试，全部通过则打印 ``[PASS] axima-hierarchical all tests passed``。

语料为真实 Axima 文本（sample.txt），纯标准库。
"""

from __future__ import annotations

import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from hierarchical import (
    HierarchicalView,
    LeveledUnit,
    build_levels,
    compress_at_level,
    progressive,
    verify_progressive,
)

SAMPLE = os.path.join(HERE, "sample.txt")


def _load() -> str:
    with open(SAMPLE, "r", encoding="utf-8") as handle:
        return handle.read()


def _units():
    return build_levels(_load())


def test_real_corpus_levels() -> None:
    units = _units()
    assert len(units) >= 8
    assert any(u.level == 0 for u in units)  # 骨架
    assert any(u.level == 1 for u in units)  # 要点
    assert any(u.level == 2 for u in units)  # 细节
    print(f"    [INFO] {len(units)} units, levels {sorted(set(u.level for u in units))}")


def test_skeleton_first() -> None:
    units = _units()
    view = compress_at_level(units, 3)
    assert all(u.level == 0 for u in view.units)
    assert view.max_level == 0


def test_budget_expands_levels() -> None:
    units = _units()
    small = compress_at_level(units, 2)
    large = compress_at_level(units, len(units))
    assert large.max_level >= small.max_level
    assert len(large.units) >= len(small.units)


def test_monotonic_inclusion() -> None:
    units = _units()
    views = progressive(units, [1, 2, 4, 6, 8])
    assert verify_progressive(views)
    print(f"    [INFO] {len(views)} views, monotonic inclusion OK")


def test_original_order_preserved() -> None:
    units = _units()
    view = compress_at_level(units, 8)
    orders = [u.order for u in view.units]
    assert orders == sorted(orders)


def test_reverse_breaks_inclusion() -> None:
    """反向验证：移除中间 view 的单元应破坏包含关系。"""
    units = _units()
    views = progressive(units, [2, 4])
    assert verify_progressive(views)
    views[1].units = [u for u in views[1].units if u.order != views[0].units[0].order]
    assert not verify_progressive(views)


def test_invalid_budget() -> None:
    try:
        compress_at_level(_units(), -1)
        raise AssertionError("expected ValueError")
    except ValueError:
        pass


def test_deterministic() -> None:
    assert build_levels(_load()) == build_levels(_load())


def main() -> int:
    tests = [
        test_real_corpus_levels,
        test_skeleton_first,
        test_budget_expands_levels,
        test_monotonic_inclusion,
        test_original_order_preserved,
        test_reverse_breaks_inclusion,
        test_invalid_budget,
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
        print(f"[FAIL] axima-hierarchical: {failures} failed")
        return 1
    print("[PASS] axima-hierarchical all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
