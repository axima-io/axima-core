"""axima-cjk · CJK 分词与压缩优化 / CJK tokenization and compression helpers."""

from cjk import (
    cjk_chunks,
    cjk_ratio,
    frequencies,
    is_cjk,
    ngrams,
    segment,
)

__all__ = ["cjk_chunks", "cjk_ratio", "frequencies", "is_cjk", "ngrams", "segment"]
