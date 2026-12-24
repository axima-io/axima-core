"""统一测试入口 / Unified test entry point.

运行全部测试，全部通过则打印 ``[PASS] axima-kb all tests passed``。

语料为真实 Axima 描述（sample.txt），纯标准库。
"""

from __future__ import annotations

import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from kb import KnowledgeGraph, Triple, extract_relations, recognize_entities

SAMPLE = os.path.join(HERE, "sample.txt")


def _load() -> list:
    with open(SAMPLE, "r", encoding="utf-8") as handle:
        return [line.strip() for line in handle if line.strip()]


def _graph() -> KnowledgeGraph:
    graph = KnowledgeGraph()
    for line in _load():
        graph.ingest(line)
    return graph


def test_real_corpus_ingest() -> None:
    """真实语料：抽取三元组 / Real corpus: extract triples."""
    graph = _graph()
    assert graph.size == 7
    print(f"    [INFO] {len(_load())} sentences -> {graph.size} triples")


def test_entity_recognition() -> None:
    """实体识别：专有名词 + 技术术语 / Recognize proper nouns and terms."""
    entities = recognize_entities("Axima-Flux 提供 BM25 词频检索。")
    assert "Axima-Flux" in entities
    assert "BM25" in entities


def test_entity_denoise() -> None:
    """实体降噪：动词前缀不混入实体 / Verb prefixes stripped from entities."""
    entities = recognize_entities("Axima 提供可验证上下文压缩引擎。")
    assert not any(e.startswith("提供") for e in entities)


def test_relation_extraction() -> None:
    """关系抽取：中文与英文模式 / Chinese and English patterns."""
    assert extract_relations("Axima 使用 BM25 检索。")[0].predicate == "使用"
    assert extract_relations("Axima provides compression.")[0].predicate == "provides"


def test_query_by_subject() -> None:
    """按主语查询 / Query by subject."""
    graph = _graph()
    results = graph.query(subject="Axima")
    predicates = {t.predicate for t in results}
    assert "使用" in predicates and "是" in predicates
    assert all(t.subject == "Axima" for t in results)


def test_query_by_predicate_and_object() -> None:
    """按关系/宾语查询 / Query by predicate/object."""
    graph = _graph()
    assert all(t.predicate == "提供" for t in graph.query(predicate="提供"))
    bm25 = graph.query(object="BM25 词频检索")
    assert len(bm25) == 1 and bm25[0].subject == "Axima"


def test_path_query() -> None:
    """多跳路径查询 / Multi-hop path query."""
    graph = _graph()
    paths = graph.path("Axima", max_hops=1)
    assert all(p[0] == "Axima" for p in paths)
    assert len(paths) >= 2


def test_verify_source() -> None:
    """三元组可追溯 / Triples are traceable."""
    graph = _graph()
    assert all(graph.verify(t) for t in graph.triples)


def test_reverse_tampered_source() -> None:
    """反向验证：篡改来源句应验不过 / Tampered source fails verification."""
    graph = _graph()
    triple = graph.triples[0]
    forged = Triple(triple.subject, triple.predicate, triple.object, "无关句子")
    assert not graph.verify(forged)


def test_deterministic() -> None:
    assert _graph().to_dict() == _graph().to_dict()


def main() -> int:
    tests = [
        test_real_corpus_ingest,
        test_entity_recognition,
        test_entity_denoise,
        test_relation_extraction,
        test_query_by_subject,
        test_query_by_predicate_and_object,
        test_path_query,
        test_verify_source,
        test_reverse_tampered_source,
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
        print(f"[FAIL] axima-kb: {failures} failed")
        return 1
    print("[PASS] axima-kb all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
