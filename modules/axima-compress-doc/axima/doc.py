"""结构感知文档压缩 / Structure-aware document compression.

把 Markdown 文档压成「大纲 + 要点」：保留标题层级（# / ## / ###）、列表项、
代码块语言标记，丢弃正文段落与空行。让人/LLM 快速看清文档结构，
而不是逐句评分。纯标准库。

Compresses Markdown into an outline: keeps heading hierarchy, list items and
code-fence language tags; drops prose paragraphs and blank lines.
Standard library only.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import List, Sequence

_HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")
_LIST_RE = re.compile(r"^\s*([-*+]|\d+\.)\s+")
_FENCE_RE = re.compile(r"^\s*```")


@dataclass
class Outline:
    """文档大纲 / Document outline."""

    lines: List[str] = field(default_factory=list)
    headings: List[str] = field(default_factory=list)
    bullets: int = 0
    original_lines: int = 0

    @property
    def reduction(self) -> float:
        """压缩比例 / Reduction ratio."""
        return 1.0 - len(self.lines) / self.original_lines if self.original_lines else 0.0

    @property
    def text(self) -> str:
        """大纲文本 / Outline text."""
        return "\n".join(self.lines)

    def to_dict(self) -> dict:
        """转为字典 / Convert to a dict."""
        return {
            "lines": list(self.lines),
            "headings": list(self.headings),
            "bullets": self.bullets,
            "original_lines": self.original_lines,
            "reduction": self.reduction,
        }


def compress_doc(text: str) -> Outline:
    """把文档压成大纲 / Compress a document into an outline."""
    lines = text.splitlines()
    outline = Outline(original_lines=len(lines))
    in_fence = False
    for raw in lines:
        stripped = raw.strip()
        if _FENCE_RE.match(raw):
            if not in_fence:
                # 代码围栏开始：保留语言标记（```）\n
                outline.lines.append(stripped)
                in_fence = True
            else:
                in_fence = False
            continue
        if in_fence:
            continue
        heading = _HEADING_RE.match(raw)
        if heading:
            outline.lines.append(raw.rstrip())
            outline.headings.append(heading.group(2).strip())
            continue
        if _LIST_RE.match(raw):
            outline.lines.append(raw.rstrip())
            outline.bullets += 1
    return outline


def verify_outline(outline: Outline, expected_headings: Sequence[str]) -> bool:
    """验证大纲保留了期望标题 / Verify expected headings survived."""
    return list(expected_headings) == outline.headings
