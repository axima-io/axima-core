"""解析器组合子 / Parser combinators.

用纯函数组合构建递归下降解析器：literal / digits / seq / alt / many /
between。每个 Parser 接收字符串返回 (值, 剩余) 或 None。
Composable recursive-descent parsers; each returns (value, rest) or None.

标准库实现，零重依赖 / Standard library only, no heavy deps.
"""

from __future__ import annotations

from typing import Any, Callable, List, Optional, Tuple

ParseResult = Optional[Tuple[Any, str]]


class Parser:
    """解析器：包装一个 (str) -> ParseResult 函数。"""

    def __init__(self, fn: Callable[[str], ParseResult]) -> None:
        self._fn = fn

    def parse(self, text: str) -> ParseResult:
        return self._fn(text)

    def __or__(self, other: "Parser") -> "Parser":
        return alt(self, other)

    def __add__(self, other: "Parser") -> "Parser":
        return seq(self, other)


def literal(s: str) -> Parser:
    """匹配字面量 / Match a literal string."""
    def fn(text: str) -> ParseResult:
        if text.startswith(s):
            return s, text[len(s):]
        return None
    return Parser(fn)


def digits() -> Parser:
    """匹配连续数字并转 int / Match digits as int."""
    def fn(text: str) -> ParseResult:
        i = 0
        while i < len(text) and text[i].isdigit():
            i += 1
        if not i:
            return None
        return int(text[:i]), text[i:]
    return Parser(fn)


def seq(*parsers: Parser) -> Parser:
    """顺序组合，返回所有结果的列表 / Sequence; returns list of results."""
    def fn(text: str) -> ParseResult:
        out: List[Any] = []
        cur = text
        for p in parsers:
            r = p.parse(cur)
            if r is None:
                return None
            val, cur = r
            out.append(val)
        return out, cur
    return Parser(fn)


def alt(*parsers: Parser) -> Parser:
    """交替选择第一个成功的解析器 / First matching parser."""
    def fn(text: str) -> ParseResult:
        for p in parsers:
            r = p.parse(text)
            if r is not None:
                return r
        return None
    return Parser(fn)


def many(p: Parser) -> Parser:
    """重复 0 次或多次 / Zero or more repetitions."""
    def fn(text: str) -> ParseResult:
        out: List[Any] = []
        cur = text
        while True:
            r = p.parse(cur)
            if r is None:
                break
            val, nxt = r
            if nxt == cur:  # 防止空匹配死循环
                break
            out.append(val)
            cur = nxt
        return out, cur
    return Parser(fn)


def between(left: Parser, p: Parser, right: Parser) -> Parser:
    """被左右分隔符包围 / Parse between delimiters."""
    def fn(text: str) -> ParseResult:
        r1 = left.parse(text)
        if r1 is None:
            return None
        r2 = p.parse(r1[1])
        if r2 is None:
            return None
        return right.parse(r2[1]) and (r2[0], right.parse(r2[1])[1])
    return Parser(fn)
