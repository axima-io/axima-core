"""自动机引擎 / Automata engine.

计算理论最底层，纯标准库实现：
- DFA：确定性有限自动机，接受/拒绝字符串
- NFA：非确定性有限自动机，ε-闭包 + 多路径模拟
- 子集构造：NFA → DFA
- DFA 最小化（Hopcroft 简化版 / 划分细化）

可验证：DFA 行为对照 Python re、NFA→DFA 等价性（同一堆测试串）、最小化后语言不变。
可反向支撑 compiler 嘅 lexer（正则 → DFA）。

Standard library only. Verifiable automata.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from typing import Dict, FrozenSet, Iterable, List, Optional, Sequence, Set, Tuple


@dataclass
class DFA:
    """确定性有限自动机 / Deterministic finite automaton."""
    states: Set[str]
    alphabet: Set[str]
    transitions: Dict[Tuple[str, str], str]  # (state, symbol) -> state
    start: str
    accept: Set[str]

    def accepts(self, text: str) -> bool:
        """是否接受字符串 / Whether the string is accepted."""
        state = self.start
        for ch in text:
            if ch not in self.alphabet:
                return False
            key = (state, ch)
            if key not in self.transitions:
                return False
            state = self.transitions[key]
        return state in self.accept

    def to_dict(self) -> dict:
        return {
            "states": sorted(self.states), "alphabet": sorted(self.alphabet),
            "transitions": {f"{s}|{c}": t for (s, c), t in sorted(self.transitions.items())},
            "start": self.start, "accept": sorted(self.accept),
        }


@dataclass
class NFA:
    """非确定性有限自动机 / Nondeterministic finite automaton."""
    states: Set[str]
    alphabet: Set[str]
    transitions: Dict[Tuple[str, str], Set[str]]  # (state, symbol) -> set(states)
    epsilon: Dict[str, Set[str]] = field(default_factory=dict)  # state -> set(states)
    start: str = ""
    accept: Set[str] = field(default_factory=set)

    def epsilon_closure(self, states: Iterable[str]) -> Set[str]:
        """ε-闭包 / Epsilon closure."""
        closure = set(states)
        stack = list(states)
        while stack:
            state = stack.pop()
            for nxt in self.epsilon.get(state, set()):
                if nxt not in closure:
                    closure.add(nxt)
                    stack.append(nxt)
        return closure

    def accepts(self, text: str) -> bool:
        """模拟 NFA（多路径 + ε）/ Simulate NFA with multiple paths."""
        current = self.epsilon_closure({self.start})
        for ch in text:
            if ch not in self.alphabet:
                return False
            next_states: Set[str] = set()
            for state in current:
                next_states |= self.transitions.get((state, ch), set())
            current = self.epsilon_closure(next_states)
            if not current:
                return False
        return bool(current & self.accept)

    def to_dfa(self) -> DFA:
        """子集构造：NFA → DFA / Subset construction."""
        start_set = frozenset(self.epsilon_closure({self.start}))
        state_sets: List[FrozenSet[str]] = [start_set]
        index = {start_set: 0}
        transitions: Dict[Tuple[str, str], str] = {}
        queue = deque([start_set])

        while queue:
            current = queue.popleft()
            current_name = f"D{index[current]}"
            for symbol in sorted(self.alphabet):
                move: Set[str] = set()
                for state in current:
                    move |= self.transitions.get((state, symbol), set())
                nxt = frozenset(self.epsilon_closure(move))
                if not nxt:
                    continue
                if nxt not in index:
                    index[nxt] = len(state_sets)
                    state_sets.append(nxt)
                    queue.append(nxt)
                transitions[(current_name, symbol)] = f"D{index[nxt]}"

        accept = {f"D{index[s]}" for s in state_sets if s & self.accept}
        return DFA({f"D{i}" for i in range(len(state_sets))}, set(self.alphabet),
                   transitions, "D0", accept)

    def to_dict(self) -> dict:
        return {
            "states": sorted(self.states), "alphabet": sorted(self.alphabet),
            "transitions": {f"{s}|{c}": sorted(t) for (s, c), t in sorted(self.transitions.items())},
            "epsilon": {s: sorted(t) for s, t in sorted(self.epsilon.items())},
            "start": self.start, "accept": sorted(self.accept),
        }


def minimize(dfa: DFA) -> DFA:
    """DFA 最小化（划分细化）/ DFA minimization by partition refinement."""
    # 初始划分：accept vs non-accept
    partition: List[Set[str]] = [set(dfa.accept), dfa.states - dfa.accept]
    partition = [p for p in partition if p]

    while True:
        new_partition: List[Set[str]] = []
        for group in partition:
            # 按转移目标所在组细化
            subgroups: Dict[Tuple, Set[str]] = {}
            for state in group:
                signature = tuple(
                    next((i for i, g in enumerate(partition) if dfa.transitions.get((state, c)) in g), -1)
                    for c in sorted(dfa.alphabet)
                )
                subgroups.setdefault(signature, set()).add(state)
            new_partition.extend(subgroups.values())
        if len(new_partition) == len(partition):
            break
        partition = new_partition

    state_to_group = {s: i for i, g in enumerate(partition) for s in g}
    new_transitions = {}
    for (s, c), t in dfa.transitions.items():
        new_transitions[(f"M{state_to_group[s]}", c)] = f"M{state_to_group[t]}"
    return DFA(
        {f"M{i}" for i in range(len(partition))}, set(dfa.alphabet), new_transitions,
        f"M{state_to_group[dfa.start]}",
        {f"M{state_to_group[s]}" for s in dfa.accept},
    )


def nfa_for_literal(pattern: str) -> NFA:
    """为字面量字符串构造 NFA（教学用）/ Build NFA for a literal string."""
    states = {f"q{i}" for i in range(len(pattern) + 1)}
    transitions: Dict[Tuple[str, str], Set[str]] = {}
    for i, ch in enumerate(pattern):
        transitions[(f"q{i}", ch)] = {f"q{i + 1}"}
    return NFA(
        states=states, alphabet=set(pattern), transitions=transitions,
        start="q0", accept={f"q{len(pattern)}"},
    )


def dfa_for_exact(word: str) -> DFA:
    """接受单个精确字符串的 DFA / DFA accepting exactly one word."""
    return nfa_for_literal(word).to_dfa()
