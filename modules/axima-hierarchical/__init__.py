"""axima-hierarchical · 分层压缩 / hierarchical compression."""

from hierarchical import (
    HierarchicalView,
    LeveledUnit,
    build_levels,
    compress_at_level,
    progressive,
    verify_progressive,
)

__all__ = [
    "HierarchicalView",
    "LeveledUnit",
    "build_levels",
    "compress_at_level",
    "progressive",
    "verify_progressive",
]
