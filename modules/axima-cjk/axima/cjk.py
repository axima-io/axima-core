"""CJK 分词与压缩优化 / CJK tokenization and compression helpers.

复用 Axima「CJK 准确」的差异化：中文分词（词典 + 正向最大匹配）、
字符 n-gram、频率统计、CJK 感知的文本切分。纯标准库，可被
``axima-agent-flux`` 压缩引擎调用，也可独立使用。

Reuse Axima's "CJK-accurate" differentiator: dictionary-based forward maximum
matching segmentation, character n-grams, frequency stats and CJK-aware text
splitting. Standard library only; callable by ``axima-agent-flux`` or standalone.

标准库实现，零重依赖 / Standard library only, no heavy deps.
"""

from __future__ import annotations

from collections import Counter
from typing import Dict, Iterable, List, Optional

# 默认词典（小而实用，可自定义覆盖）/ Small default dictionary (overridable).
DEFAULT_DICT: List[str] = [
    "中文", "中文分词", "分词", "人工智能", "人工", "智能", "机器学习",
    "深度学习", "神经网络", "大模型", "模型", "上下文", "压缩", "上下文压缩",
    "可验证", "确定性", "零成本", "检索", "增强", "检索增强", "知识库",
    "向量", "嵌入", "语义", "搜索", "记忆", "长期记忆", "工具", "智能体",
    "代理", "规划", "执行", "评估", "轨迹", "工作流", "工作流编排",
    "你好", "世界", "我们", "他们", "这是", "一个", "可以", "使用",
]

# CJK  Unified Ideographs 范围 / CJK Unified Ideographs range.
_CJK_START = 0x4E00
_CJK_END = 0x9FFF


def is_cjk(char: str) -> bool:
    """判断单字符是否为 CJK 汉字 / Whether a char is a CJK ideograph."""
    return len(char) == 1 and _CJK_START <= ord(char) <= _CJK_END


def cjk_ratio(text: str) -> float:
    """文本中 CJK 字符占比 / Ratio of CJK characters in the text."""
    if not text:
        return 0.0
    count = sum(1 for ch in text if is_cjk(ch))
    return count / len(text)


def segment(text: str, dictionary: Optional[Iterable[str]] = None) -> List[str]:
    """正向最大匹配分词 / Forward maximum matching segmentation.

    非 CJK 字符（字母/数字/标点）按连续段聚合；CJK 按词典最大匹配切分。
    Non-CJK runs are grouped; CJK is split by dictionary max match.
    """
    words = list(dictionary) if dictionary is not None else DEFAULT_DICT
    max_len = max((len(w) for w in words), default=1)
    word_set = set(words)

    result: List[str] = []
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if not is_cjk(ch):
            # 聚合连续非 CJK 字符（跳过空白逐字符处理）/ group non-CJK run
            j = i + 1
            while j < n and not is_cjk(text[j]) and not text[j].isspace():
                j += 1
            if j > i:
                result.append(text[i:j])
            i = j
            continue
        # CJK: 正向最大匹配 / forward maximum match
        end = min(n, i + max_len)
        matched = None
        for k in range(end, i, -1):
            candidate = text[i:k]
            if candidate in word_set:
                matched = candidate
                break
        if matched is None:
            matched = ch
        result.append(matched)
        i += len(matched)
    return result


def ngrams(text: str, n: int, cjk_only: bool = False) -> List[str]:
    """字符 n-gram（按字符，适合中文）/ Character n-grams.

    ``cjk_only=True`` 时只保留全由 CJK 字符组成的 gram。
    With ``cjk_only=True``, keep only grams made entirely of CJK chars.
    """
    if n < 1:
        return []
    result: List[str] = []
    for i in range(len(text) - n + 1):
        gram = text[i:i + n]
        if cjk_only and not all(is_cjk(ch) for ch in gram):
            continue
        result.append(gram)
    return result


def frequencies(tokens: Iterable[str]) -> Dict[str, int]:
    """词频统计 / Token frequency counts."""
    return dict(Counter(tokens))


def cjk_chunks(text: str, max_chars: int) -> List[str]:
    """按 CJK 感知把文本切成不超过 max_chars 的块（不拆代理对）。

    Split text into chunks of at most max_chars, CJK-aware (never split a
    surrogate pair). Used by compression pipelines that need bounded segments.
    """
    if max_chars < 1:
        raise ValueError("max_chars must be >= 1")
    chunks: List[str] = []
    current: List[str] = []
    size = 0
    for ch in text:
        if size + 1 > max_chars:
            chunks.append("".join(current))
            current = []
            size = 0
        current.append(ch)
        size += 1
    if current:
        chunks.append("".join(current))
    return chunks
