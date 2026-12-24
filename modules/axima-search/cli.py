"""axima-search 的 axima-cli 插件."""
from __future__ import annotations
import json
from search import InvertedIndex, Trie, boolean_query, levenshtein

def _cmd_query(args) -> int:
    idx = InvertedIndex()
    idx.add("d1", "cat dog"); idx.add("d2", "cat bird"); idx.add("d3", "dog fish")
    expr = " ".join(args.extra) or "cat AND dog"
    print(json.dumps({"expr": expr, "hits": boolean_query(idx, expr)}, ensure_ascii=False, indent=2))
    return 0


def register(cli):
    cli.register(__import__("cli").Command("search-query", "Boolean search query", _cmd_query, "axima-search"))
