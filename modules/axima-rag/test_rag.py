"""统一测试入口 / Unified test entry point.

运行 axima-rag 全部测试，全部通过则打印
``[PASS] axima-rag all tests passed``。

纯标准库（unittest 风格断言，零第三方依赖）。
Pure standard library (unittest-style assertions, zero third-party deps).

运行方式 / Run::

    py test_rag.py
    python test_rag.py
"""

from __future__ import annotations

import os
import sys
import traceback

# 确保同目录模块可直接导入 / Ensure sibling imports.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from rag import BM25Index, Chunk, Document, chunk_text, tokenize


def test_tokenize_english() -> None:
    assert tokenize("Hello world hello") == ["hello", "world", "hello"]


def test_tokenize_chinese() -> None:
    tokens = tokenize("中文分词", cjk_bigrams=False)
    assert tokens == ["中", "文", "分", "词"]
    with_bigrams = tokenize("中文分词", cjk_bigrams=True)
    assert "中文" in with_bigrams
    assert "文分" in with_bigrams


def test_chunk_text() -> None:
    assert chunk_text("abcdef", 2) == ["ab", "cd", "ef"]
    assert chunk_text("abcde", 2, overlap=1) == ["ab", "bc", "cd", "de"]
    assert chunk_text("", 2) == []


def test_chunk_invalid() -> None:
    for size, overlap in [(0, 0), (2, -1), (2, 2)]:
        try:
            chunk_text("x", size, overlap)
            raise AssertionError("expected ValueError")
        except ValueError:
            pass


def test_index_and_search() -> None:
    idx = BM25Index()
    idx.add(Chunk("c1", "d1", "python programming language"))
    idx.add(Chunk("c2", "d2", "java programming language"))
    assert idx.size == 2
    hits = idx.search("python", top_k=2)
    assert hits
    assert hits[0].chunk_id == "c1"
    assert "python" in hits[0].contributions


def test_search_relevance_order() -> None:
    idx = BM25Index()
    idx.add(Chunk("a", "d1", "the cat sat on the mat"))
    idx.add(Chunk("b", "d2", "the dog sat on the log"))
    idx.add(Chunk("c", "d3", "python data structures and algorithms"))
    hits = idx.search("python data", top_k=3)
    assert hits[0].chunk_id == "c"


def test_add_documents() -> None:
    idx = BM25Index()
    docs = [Document("doc1", "a" * 20)]
    chunks = idx.add_documents(docs, chunk_size=5, overlap=0)
    assert len(chunks) == 4
    assert idx.size == 4
    assert chunks[0].id == "doc1::0"


def test_duplicate_chunk_raises() -> None:
    idx = BM25Index()
    idx.add(Chunk("x", "d", "hello"))
    try:
        idx.add(Chunk("x", "d", "world"))
        raise AssertionError("expected ValueError")
    except ValueError:
        pass


def test_empty_text_chunk_no_crash() -> None:
    idx = BM25Index()
    idx.add(Chunk("empty", "d", ""))
    hits = idx.search("anything")
    assert hits == []


def test_hit_to_dict() -> None:
    idx = BM25Index()
    idx.add(Chunk("c", "d", "hello world"))
    hit = idx.search("hello")[0]
    data = hit.to_dict()
    assert data["chunk_id"] == "c"
    assert isinstance(data["contributions"], dict)


def main() -> int:
    tests = [
        test_tokenize_english,
        test_tokenize_chinese,
        test_chunk_text,
        test_chunk_invalid,
        test_index_and_search,
        test_search_relevance_order,
        test_add_documents,
        test_duplicate_chunk_raises,
        test_empty_text_chunk_no_crash,
        test_hit_to_dict,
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
        print(f"[FAIL] axima-rag: {failures} test(s) failed")
        return 1
    print("[PASS] axima-rag all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
