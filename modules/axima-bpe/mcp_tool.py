"""axima-bpe 的 MCP 工具 / MCP tools. handler 返回 JSON 字符串。"""

from __future__ import annotations

import json
from typing import Any

from bpe import BPETokenizer

DEFAULT_CORPUS = ["Axima 可验证上下文压缩引擎", "Axima 可验证上下文压缩引擎",
                  "评分竞争双通道去重撤销检测", "零模型零成本多轮不漂移"]


def _encode(args: dict) -> str:
    corpus = args.get("corpus") or DEFAULT_CORPUS
    tok = BPETokenizer().learn(corpus, int(args.get("merges", 30)))
    text = args.get("text", "")
    tokens = tok.encode(text)
    return json.dumps({"tokens": tokens, "count": len(tokens),
                       "roundtrip_ok": tok.decode(tokens) == text}, ensure_ascii=False)


def _count(args: dict) -> str:
    corpus = args.get("corpus") or DEFAULT_CORPUS
    tok = BPETokenizer().learn(corpus, int(args.get("merges", 30)))
    text = args.get("text", "")
    return json.dumps({"text": text, "subword_tokens": tok.token_count(text)}, ensure_ascii=False)


def register(server: Any) -> None:
    from mcp import Tool

    schema = {"type": "object", "properties": {
        "text": {"type": "string"}, "corpus": {"type": "array"}, "merges": {"type": "integer"},
    }}
    server.register(Tool("bpe_encode", "BPE 编码文本（无损可逆）", schema, _encode))
    server.register(Tool("bpe_count", "精确子词 token 计数", schema, _count))
