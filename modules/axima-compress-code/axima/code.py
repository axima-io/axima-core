"""符号感知代码压缩 / Symbol-aware code compression.

把代码压成「骨架」：保留 import、函数/类签名与 docstring，用 ``...`` 代替
函数体，让人/LLM 快速看清一个模块的结构与依赖，而不是逐行评分删注释。
纯标准库（用 tokenize/ast 思考，但实现用稳健的正则，避免 ast 解析失败）。

Compresses source into a skeleton: keeps imports and signatures, replaces
bodies with ``...``, so a human/LLM sees structure and dependencies fast.
Standard library only.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Dict, List, Sequence

_DEF_RE = re.compile(r"^(\s*)(async\s+def|def|class)\s+([A-Za-z_]\w*)\s*(.*)$")
_IMPORT_RE = re.compile(r"^\s*(import|from)\s+")
_DECORATOR_RE = re.compile(r"^\s*@")


@dataclass
class Skeleton:
    """压缩结果 / Compression result."""

    lines: List[str]
    symbols: List[str] = field(default_factory=list)
    imports: List[str] = field(default_factory=list)
    original_lines: int = 0

    @property
    def reduction(self) -> float:
        """压缩比例 / Reduction ratio."""
        return 1.0 - len(self.lines) / self.original_lines if self.original_lines else 0.0

    @property
    def text(self) -> str:
        """骨架文本 / Skeleton text."""
        return "\n".join(self.lines)

    def to_dict(self) -> dict:
        """转为字典 / Convert to a dict."""
        return {
            "lines": list(self.lines),
            "symbols": list(self.symbols),
            "imports": list(self.imports),
            "original_lines": self.original_lines,
            "reduction": self.reduction,
        }


def _signature(line: str) -> str:
    """把 def/class 行规范化为签名（去掉尾随冒号外的实现细节）/ Normalize signature."""
    return line.rstrip()


def compress_code(source: str, keep_docstrings: bool = True) -> Skeleton:
    """把源码压成骨架 / Compress source into a skeleton.

    保留：import、装饰器、def/class 签名、模块级 docstring 首行、类/函数
    内的 docstring 首行。函数体用 ``...`` 替代。
    """
    lines = source.splitlines()
    skeleton: List[str] = []
    symbols: List[str] = []
    imports: List[str] = []
    in_docstring = False
    doc_quote = ""
    pending_def_indent: int | None = None

    for raw in lines:
        stripped = raw.strip()

        # 模块级/块级 docstring：保留首行，跳过其余
        if in_docstring:
            skeleton.append(f"{_leading(raw)}...")
            if doc_quote in stripped:
                in_docstring = False
            continue

        if stripped.startswith(('"""', "'''")):
            quote = '"""' if stripped.startswith('"""') else "'''"
            # 单行 docstring
            if stripped.count(quote) >= 2:
                skeleton.append(_leading(raw) + stripped)
            else:
                skeleton.append(_leading(raw) + stripped + " ...")
                in_docstring = True
                doc_quote = quote
            continue

        if _IMPORT_RE.match(raw):
            skeleton.append(raw)
            imports.append(stripped)
            continue

        if _DECORATOR_RE.match(raw):
            skeleton.append(raw)
            continue

        match = _DEF_RE.match(raw)
        if match:
            indent, kind, name, rest = match.groups()
            signature = f"{indent}{kind} {name}{rest}"
            # 签名结束于最后一个冒号（类型注解里的冒号如 key: str 不能截断）
            if ":" in rest:
                before = rest.rsplit(":", 1)[0]
                signature = f"{indent}{kind} {name}{before}: ..."
            skeleton.append(signature)
            symbols.append(name)
            pending_def_indent = len(indent)
            continue

        # 函数体/类体：用 ... 代替（保留缩进层级感）
        if pending_def_indent is not None and stripped:
            current_indent = len(raw) - len(raw.lstrip())
            if current_indent > pending_def_indent:
                # 已在 body，跳过；由下一个 def/class 或 dedent 结束
                continue
            pending_def_indent = None

        # 顶层赋值/常量：保留（如 __all__、配置）
        if stripped and not raw.startswith((" ", "\t")):
            skeleton.append(raw)

    return Skeleton(skeleton, symbols, imports, len(lines))


def _leading(line: str) -> str:
    """返回行的前导空白 / Leading whitespace."""
    return line[: len(line) - len(line.lstrip())]


def verify_skeleton(skeleton: Skeleton, original_symbols: Sequence[str]) -> bool:
    """验证骨架保留了所有符号 / Verify all symbols survived."""
    return set(original_symbols) <= set(skeleton.symbols)
