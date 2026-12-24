"""axima-automata 的 MCP 工具 / MCP tools. handler 返回 JSON 字符串。"""

from __future__ import annotations

import json
from typing import Any

from automata import dfa_for_exact, minimize, nfa_for_literal


def _match(args: dict) -> str:
    word = args.get("word", "abac")
    tests = args.get("inputs") or ["", "abac", "x"]
    nfa = nfa_for_literal(word)
    dfa = nfa.to_dfa()
    mini = minimize(dfa)
    rows = [{"input": t, "nfa": nfa.accepts(t), "dfa": dfa.accepts(t),
             "min": mini.accepts(t), "exact": t == word} for t in tests]
    return json.dumps({"word": word, "dfa_states": len(dfa.states),
                       "min_states": len(mini.states), "results": rows}, ensure_ascii=False)


def register(server: Any) -> None:
    from mcp import Tool

    server.register(Tool("auto_match", "NFA→DFA→最小化精确匹配验证",
        {"type": "object", "properties": {"word": {"type": "string"}, "inputs": {"type": "array"}}}, _match))
