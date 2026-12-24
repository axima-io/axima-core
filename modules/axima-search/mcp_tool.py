from mcp import Tool


def _query(args):
    from search import InvertedIndex, boolean_query
    idx = InvertedIndex()
    for doc_id, text in args.get("docs", {"d1": "cat dog", "d2": "cat bird"}).items():
        idx.add(doc_id, text)
    return {"hits": boolean_query(idx, args.get("expr", "cat"))}


def register(server):
    server.register(Tool("search_query", "Boolean search query",
        {"type": "object", "properties": {"expr": {"type": "string"}, "docs": {"type": "object"}}}, _query))
