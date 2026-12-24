"""axima-automata 的 axima-cli 插件 / CLI plugin."""

from __future__ import annotations

import json
from typing import Any

from automata import dfa_for_exact, minimize, nfa_for_literal


def _cmd_match(args) -> int:
    extra = list(args.extra)
    word = extra[0] if extra else "abac"
    tests = extra[1:] if len(extra) > 1 else ["", "a", "ab", "abac", "x", "abacabac"]
    nfa = nfa_for_literal(word)
    dfa = nfa.to_dfa()
    mini = minimize(dfa)
    rows = []
    for text in tests:
        rows.append({
            "input": text,
            "nfa": nfa.accepts(text),
            "dfa": dfa.accepts(text),
            "min": mini.accepts(text),
            "exact": text == word,
        })
    print(json.dumps({
        "word": word, "dfa_states": len(dfa.states), "min_states": len(mini.states),
        "results": rows,
    }, ensure_ascii=False, indent=2))
    return 0


class _Command:
    def __init__(self, name, description, handler, module):
        self.name = name
        self.description = description
        self.handler = handler
        self.module = module

    def to_dict(self):
        return {"name": self.name, "description": self.description, "module": self.module}


def register(cli: Any) -> None:
    cli.register(_Command("auto-match", "构造 NFA→DFA→最小化并验证精确匹配", _cmd_match, "axima-automata"))
