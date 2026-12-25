"""零模型自信息 / surprisal 上下文修剪 / Zero-model surprisal context pruning.

参照 LLMLingua 系列（arXiv:2310.05736、arXiv:2403.12968）「按信息量修剪 token」的思想，
用纯标准库 n-gram 统计 surprisal 作为替代评分（诚实声明：这是 n-gram 信息熵代理，
不是神经网络 LLM 困惑度），并对数字、文件路径、标识符与哈希等关键状态强制保留。
"""

from __future__ import annotations

import math
import re
from collections import Counter
from typing import Dict, List, Optional, Sequence, Tuple

TOKEN_PATTERN = re.compile(r"[A-Za-z_][\w./\\:-]*|\d+(?:\.\d+)?|[\u4e00-\u9fff]|[^\s]", re.UNICODE)
HEX_RE = re.compile(r"^[0-9a-fA-F]{8,64}$")
IDENT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*_[A-Za-z0-9_]+$")


def tokenize(text: str) -> List[str]:
    """切分为可重建的 token 序列（英文单词/路径/数字/标识符整体保留，中文按字）。"""
    if not text:
        return []
    return [m.group(0) for m in TOKEN_PATTERN.finditer(text)]


def is_protected_token(tok: str) -> bool:
    """关键状态 token 强制保留：数字、文件路径、下划线标识符、hex 哈希。"""
    if not tok:
        return False
    if any(ch.isdigit() for ch in tok):
        return True
    if "/" in tok or "\\" in tok:
        return True
    if IDENT_RE.match(tok):
        return True
    if HEX_RE.match(tok):
        return True
    return False


class SurprisalPruner:
    """基于参考语料 n-gram 统计的确定性 surprisal 修剪器。"""

    def __init__(self, alpha: float = 0.1) -> None:
        if alpha <= 0:
            raise ValueError("alpha must be positive")
        self.alpha = float(alpha)
        self.prev_counts: Counter = Counter()
        self.bigram_counts: Counter = Counter()
        self.vocab: set = set()
        self._fitted = False

    def fit(self, corpus: Sequence[str]) -> "SurprisalPruner":
        for text in corpus:
            toks = tokenize(text)
            prev = "<s>"
            for t in toks:
                self.bigram_counts[(prev, t)] += 1
                self.prev_counts[prev] += 1
                self.vocab.add(t)
                prev = t
        self._fitted = True
        return self

    def _cond_prob(self, prev: str, tok: str) -> float:
        v_eff = max(len(self.vocab), 1)
        num = self.bigram_counts[(prev, tok)] + self.alpha
        den = self.prev_counts[prev] + self.alpha * v_eff
        return num / den

    def score_tokens(self, text: str, query: Optional[str] = None) -> List[Tuple[str, float]]:
        """返回 [(token, score)]，分数范围 [0, 1]，越高越值得保留。"""
        toks = tokenize(text)
        if not toks:
            return []
        v_eff = max(len(self.vocab), 1)
        norm_denom = max(math.log2(v_eff + 1.0), 1.0)
        query_toks = set(tokenize(query)) if query else set()
        scores: List[Tuple[str, float]] = []
        prev = "<s>"
        for t in toks:
            p = self._cond_prob(prev, t)
            raw_s = -math.log2(max(p, 1e-12))
            norm_s = min(max(raw_s / norm_denom, 0.0), 1.0)
            if query_toks:
                overlap = 1.0 if t in query_toks else 0.0
                score = 0.65 * norm_s + 0.35 * overlap
            else:
                score = norm_s
            scores.append((t, score))
            prev = t
        return scores

    def prune(
        self,
        text: str,
        keep_ratio: float = 0.5,
        query: Optional[str] = None,
        protect: bool = True,
    ) -> Dict:
        """按比例保留信息分最高的 token；保护关键 token；按原文顺序重建文本。"""
        if keep_ratio < 0.0 or keep_ratio > 1.0:
            raise ValueError("keep_ratio must be in [0, 1]")
        matches = list(TOKEN_PATTERN.finditer(text or ""))
        n = len(matches)
        if n == 0:
            return {
                "text": text or "",
                "original_tokens": 0,
                "kept_tokens": 0,
                "removed_tokens": 0,
                "protected_tokens": 0,
                "compression_ratio": 1.0,
                "budget": 0,
                "budget_exceeded": False,
            }

        scores = self.score_tokens(text, query)
        protected_flags = [
            (is_protected_token(tok) if protect else False)
            for tok, _ in scores
        ]
        protected_idx = [i for i, flag in enumerate(protected_flags) if flag]
        budget = int(math.floor(n * keep_ratio + 1e-9))
        budget_exceeded = False

        if len(protected_idx) >= budget:
            keep_set = set(protected_idx)
            if len(keep_set) > budget:
                budget_exceeded = True
                budget = len(keep_set)
        else:
            remaining = budget - len(protected_idx)
            candidates = [(scores[i][1], -i, i) for i in range(n) if not protected_flags[i]]
            candidates.sort(reverse=True)
            chosen = {i for _, _, i in candidates[:max(0, remaining)]}
            keep_set = set(protected_idx) | chosen

        kept_indices = sorted(keep_set)
        pieces: List[str] = []
        cursor = 0
        prev_kept_end = 0
        for i in kept_indices:
            m = matches[i]
            if not pieces:
                pieces.append(text[m.start():m.end()])
            else:
                pieces.append(text[prev_kept_end:m.end()])
            cursor = m.end()
            prev_kept_end = cursor
        # 若末尾有非空白字符而未被选中，不补回；保证输出完全由保留区间组成
        out_text = "".join(pieces) if pieces else text[matches[kept_indices[0]].start():matches[kept_indices[-1]].end()]

        return {
            "text": out_text,
            "original_tokens": n,
            "kept_tokens": len(kept_indices),
            "removed_tokens": n - len(kept_indices),
            "protected_tokens": len(protected_idx),
            "compression_ratio": round(len(kept_indices) / n, 6),
            "budget": budget,
            "budget_exceeded": budget_exceeded,
        }
