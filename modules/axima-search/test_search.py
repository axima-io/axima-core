"""axima-search 算法测试 / Algorithm tests."""
from __future__ import annotations
import os, sys, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from search import InvertedIndex, Trie, boolean_query, fuzzy_search, levenshtein


def test_trie():
    t = Trie()
    for w in ["car", "cat", "cart", "dog"]:
        t.insert(w)
    assert set(t.search("car")) == {"car", "cart"}
    assert t.contains("cat") and not t.contains("ca")


def test_levenshtein():
    assert levenshtein("kitten", "sitting") == 3
    assert levenshtein("abc", "abc") == 0
    assert levenshtein("", "abc") == 3


def test_fuzzy_search():
    hits = fuzzy_search("cat", ["cat", "bat", "dog", "cart"], max_dist=1)
    assert hits == [("bat", 1), ("cat", 0)] or dict(hits).get("cat") == 0
    assert "dog" not in dict(hits)


def test_inverted_index_and_or_not():
    idx = InvertedIndex()
    idx.add("d1", "cat dog")
    idx.add("d2", "cat bird")
    idx.add("d3", "dog fish")
    assert idx.boolean_query("cat AND dog") == ["d1"]
    assert idx.boolean_query("cat OR fish") == ["d1", "d2", "d3"]
    assert idx.boolean_query("cat NOT dog") == ["d2"]


def test_boolean_query_parens():
    idx = InvertedIndex()
    idx.add("d1", "cat dog")
    idx.add("d2", "cat bird")
    idx.add("d3", "fish")
    assert boolean_query(idx, "cat AND (dog OR bird)") == ["d1", "d2"]


def test_cjk_tokens():
    idx = InvertedIndex()
    idx.add("d1", "中文分词")
    assert idx.search_term("中") == {"d1"}


def main():
    tests = [test_trie, test_levenshtein, test_fuzzy_search,
             test_inverted_index_and_or_not, test_boolean_query_parens, test_cjk_tokens]
    fails = 0
    for fn in tests:
        try:
            fn(); print(f"[PASS] {fn.__name__}")
        except Exception:
            fails += 1; print(f"[FAIL] {fn.__name__}"); traceback.print_exc()
    if fails:
        print(f"[FAIL] axima-search: {fails} failed"); return 1
    print("[PASS] axima-search all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
