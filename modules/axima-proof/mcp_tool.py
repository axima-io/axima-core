"""axima-proof 的 MCP 工具 / MCP tools for axima-proof.

把 proof-issue / proof-verify 暴露为 MCP 工具，Agent 可通过标准 tools/call
实际调用（不是只跑代码检测）。工具由注册时提供，不执行任意代码。
"""

from __future__ import annotations

import json
import os
from typing import Any

from proof import Evidence, fingerprint_corpus, measure_and_commit, verify_evidence

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_CORPUS = os.path.join(HERE, "corpus.txt")


def _measure(texts):
    import re
    units = lambda text: set(re.findall(r"[a-z0-9]+|[一-鿿]", text.lower()))
    kept = texts[: max(1, len(texts) // 2)]
    kept_units: set = set()
    for text in kept:
        kept_units |= units(text)
    scores = []
    for text in texts:
        u = units(text)
        scores.append(len(u & kept_units) / len(u) if u else 1.0)
    return {"fidelity": round(sum(scores) / len(scores), 6) if scores else 0.0}


def _load_corpus() -> list:
    with open(DEFAULT_CORPUS, "r", encoding="utf-8") as handle:
        return [line.strip() for line in handle if line.strip()]


def _issue(args: dict) -> str:
    """返回 JSON 字符串——axima-mcp 用 str(result) 包装，必须本身是合法 JSON。"""
    texts = _load_corpus()
    evidence = measure_and_commit(
        texts, args.get("algorithm", "top-k"), args.get("version", "1.0"), _measure
    )
    return json.dumps(evidence.to_dict(), ensure_ascii=False)


def _verify(args: dict) -> str:
    texts = _load_corpus()
    try:
        evidence = Evidence(**args["evidence"])
    except (KeyError, TypeError) as exc:
        return json.dumps({"ok": False, "error": str(exc)})
    return json.dumps({"ok": verify_evidence(evidence, texts, _measure)})


def _fp(args: dict) -> str:
    return json.dumps({"fingerprint": fingerprint_corpus(_load_corpus())})


def register(server: Any) -> None:
    """注册 MCP 工具 / Register MCP tools."""
    from mcp import Tool  # axima-mcp 提供

    server.register(Tool(
        "proof_corpus_fingerprint",
        "返回固定真实语料的指纹（sha256）",
        {"type": "object", "properties": {}},
        _fp,
    ))
    server.register(Tool(
        "proof_issue",
        "对真实语料测量保真率并生成防篡改证据（数字由基准计算，不接受自报）",
        {
            "type": "object",
            "properties": {
                "algorithm": {"type": "string"},
                "version": {"type": "string"},
            },
        },
        _issue,
    ))
    server.register(Tool(
        "proof_verify",
        "独立复算验证一条证据是否被篡改",
        {
            "type": "object",
            "properties": {"evidence": {"type": "object"}},
            "required": ["evidence"],
        },
        _verify,
    ))
