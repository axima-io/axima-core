"""端到端可复现基准 / End-to-end reproducible benchmark.

把 Axima 所有压缩模块放到同一条可复现流水线上：固定真实语料 → 真实调用
每个模块 → 统一口径计分 → 跑两次确定性校验 → 整轮结果 hash 承诺。任何人
拿到同一份语料与模块，可重跑并复算出同一承诺；篡改任一结果即验不过。

Runs every Axima compression module through one reproducible pipeline: fixed
real corpus -> real module calls -> score with an explicit ruler -> run-twice
determinism check -> hash commitment of the whole run. Anyone with the same
corpus and modules can re-run and recompute the identical commitment; tamper
with any single result and verification fails.

关键诚实点 / Honesty note: 不同压缩对象（句子 / 代码 / 结构化数据 / 无损字节流）
不可强行塞进同一个数字横比。本模块分 track，每条结果标注 score_kind 口径，
**只在同一口径内排序**，跨轨仅并列展示、不比较优劣。

纯标准库 / Standard library only.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import re
import sys
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Sequence, Tuple

SUITE_VERSION = "1.0"

_WORD_RE = re.compile(r"[a-z0-9]+")
_STOPWORDS = {
    "the", "a", "an", "of", "and", "or", "to", "in", "is", "it", "for",
    "的", "了", "是", "和", "在", "与", "这", "那", "有", "也",
}

# 固定真实语料：本轮 Axima 工作的真实句子（非杜撰数字，非虚构文本）。
DEFAULT_CORPUS: List[str] = [
    "axima-compress 用双通道保留、近似去重同撤销检测压缩上下文。",
    "实测 README 51 单元压到 8 单元，保真度 0.265。",
    "axima-proof 把测量函数源码指纹纳入承诺，防止虚报数据。",
    "axima-reversible 用 token 字典加差分编码做到逐字无损还原。",
    "axima-hierarchical 分 L0 骨架、L1 要点、L2 细节三级。",
    "信息单元按英文词、中文字切分，去掉停用词。",
    "贪心最大覆盖每步选覆盖最多未覆盖信息的单元。",
    "全部模块纯标准库、平坦结构、双语 README、MIT 许可。",
]


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def units(text: str) -> set:
    """信息单元：英文按词、中文按字，去停用词（与 benchmark/corpus 同口径）。"""
    words = [w for w in _WORD_RE.findall(text.lower()) if w not in _STOPWORDS]
    cjk = [ch for ch in text if "\u4e00" <= ch <= "\u9fff" and ch not in _STOPWORDS]
    return set(words + cjk)


def fidelity(original: Sequence[str], kept: Sequence[str]) -> float:
    """保真度：原文每条被保留单元覆盖的比例均值（与 benchmark/corpus 同定义）。"""
    kept_units: set = set()
    for text in kept:
        kept_units |= units(text)
    scores = []
    for text in original:
        u = units(text)
        scores.append(len(u & kept_units) / len(u) if u else 1.0)
    return sum(scores) / len(scores) if scores else 0.0


def corpus_fingerprint(corpus: Sequence[str]) -> str:
    """语料指纹（顺序无关）/ Order-independent corpus fingerprint."""
    return _sha256(json.dumps(sorted(corpus), ensure_ascii=False, sort_keys=True))


def _load_module(base_dir: str, repo: str, filename: str):
    """从兄弟仓库动态加载模块源文件；零硬编码 import，独立 clone 也能跑。"""
    path = os.path.join(base_dir, f"axima-{repo}", filename)
    name = f"_suite_mod_{repo.replace('-', '_')}"
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


# 每条结果带 score_kind 口径，跨口径不比较。
@dataclass
class Result:
    module: str
    track: str          # text | structure | lossless
    case: str
    budget: int
    score_kind: str     # 口径标签
    score: float        # 该口径下的真实分数
    original: int       # 原始规模（句子数 / 原始符号数 / 原始行数 ...）
    kept: int           # 保留规模
    reduction: float    # 1 - kept/original
    metrics: Dict[str, Any] = field(default_factory=dict)
    deterministic: bool = True

    def to_dict(self) -> dict:
        return {
            "module": self.module, "track": self.track, "case": self.case,
            "budget": self.budget, "score_kind": self.score_kind,
            "score": round(self.score, 6), "original": self.original,
            "kept": self.kept, "reduction": round(self.reduction, 6),
            "metrics": self.metrics, "deterministic": self.deterministic,
        }


@dataclass
class Run:
    version: str
    corpus_fp: str
    budgets: List[int]
    results: List[Result]
    commitment: str

    def to_dict(self) -> dict:
        return {
            "version": self.version, "corpus_fp": self.corpus_fp,
            "budgets": list(self.budgets),
            "results": [r.to_dict() for r in self.results],
            "commitment": self.commitment,
        }

    def verify(self) -> bool:
        """重算承诺并核对确定性标记。"""
        if not all(r.deterministic for r in self.results):
            return False
        return self.commitment == compute_commitment(
            self.version, self.corpus_fp, self.budgets, self.results
        )


def compute_commitment(
    version: str, corpus_fp: str, budgets: Sequence[int], results: Sequence[Result]
) -> str:
    """整轮结果的规范化 hash 承诺。"""
    payload = {
        "version": version,
        "corpus_fp": corpus_fp,
        "budgets": list(budgets),
        "results": [r.to_dict() for r in results],
    }
    canonical = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return _sha256(canonical)


# ---------------------------------------------------------------------------
# 真实适配器：统一签名 fn(texts, budget) -> (kept_texts, metrics)
# text 轨用 kept_texts 算统一 fidelity；其余轨 kept_texts 为空、用 metrics。
# ---------------------------------------------------------------------------
Adapter = Callable[[Sequence[str], int], Tuple[List[str], Dict[str, Any]]]


def _build_adapters(base_dir: str) -> Dict[str, Tuple[str, Adapter]]:
    """加载全部真实模块并返回 {名字: (track, 适配器)}。"""
    compress = _load_module(base_dir, "compress", "compress.py")
    quality = _load_module(base_dir, "compress-quality", "quality.py")
    hier = _load_module(base_dir, "hierarchical", "hierarchical.py")
    code = _load_module(base_dir, "compress-code", "code.py")
    doc = _load_module(base_dir, "compress-doc", "doc.py")
    data = _load_module(base_dir, "compress-data", "data.py")
    rev = _load_module(base_dir, "reversible", "reversible.py")

    def a_compress(texts, budget):
        items = [compress.Item(id=f"u{i}", text=t) for i, t in enumerate(texts)]
        res = compress.FluxCompressor().compress(items, budget)
        kept = [it.text for it in res.kept]
        return kept, {"strategy": res.strategy, "dedup": res.trace.dedup_count if res.trace else 0}

    def a_quality(texts, budget):
        res = quality.greedy_cover_compress(list(texts), budget)
        return list(res.kept), {"strategy": res.strategy, "dedup_removed": res.dedup_removed}

    def a_hier(texts, budget):
        # 把多句合并为带层级的单元，再按 budget 展开
        units_list = []
        for t in texts:
            units_list.extend(hier.build_levels(t))
        view = hier.compress_at_level(units_list, budget)
        return [u.text for u in view.units], {"max_level": view.max_level}

    code_sample = (
        "import os\n"
        "def load(path: str) -> str:\n"
        "    \"\"\"读取文件。\"\"\"\n"
        "    with open(path, 'r', encoding='utf-8') as f:\n"
        "        return f.read()\n"
        "class Store:\n"
        "    def put(self, key: str, value: int) -> None:\n"
        "        \"\"\"存一个键值对。\"\"\"\n"
        "        self.data[key] = value\n"
    )
    doc_sample = (
        "# 标题一\n正文段落一。\n## 子标题\n- 列表项 A\n- 列表项 B\n"
        "# 标题二\n正文段落二。\n```python\nprint('x')\n```\n"
    )
    data_sample = {
        "name": "axima",
        "meta": {"version": 1, "stable": True, "tags": ["compress", "proof"]},
        "count": 8,
    }
    def a_code(_texts, budget):
        sk = code.compress_code(code_sample)
        orig_symbols = ["load", "Store", "put"]
        ok = code.verify_skeleton(sk, orig_symbols)
        lines_after = len(sk.lines)
        lines_before = sk.original_lines or len(code_sample.splitlines())
        return [], {
            "symbol_retention": round(sum(s in sk.symbols for s in orig_symbols) / len(orig_symbols), 6),
            "line_reduction": round(1 - lines_after / lines_before, 6),
            "verified": ok, "symbols": len(sk.symbols),
        }

    def a_doc(_texts, budget):
        ol = doc.compress_doc(doc_sample)
        expected = [h for h in ["标题一", "子标题", "标题二"]]
        ok = doc.verify_outline(ol, expected)
        lines_before = len(doc_sample.splitlines())
        lines_after = len(ol.lines) if hasattr(ol, "lines") else len(str(ol.outline).splitlines())
        return [], {
            "heading_retention": round(len(ol.headings) / len(expected), 6),
            "line_reduction": round(1 - lines_after / lines_before, 6),
            "verified": ok, "headings": len(ol.headings),
        }

    def a_data(_texts, budget):
        res = data.compress_data(data_sample, budget)
        ok = data.verify_structure(res, data_sample)
        total = len(data.flatten(data_sample))
        return [], {
            "type_fidelity": 1.0 if ok else 0.0,
            "kept_fields": len(res.fields) if hasattr(res, "fields") else len(res.kept),
            "total_fields": total, "verified": ok,
        }

    def a_rev(texts, budget):
        text = "".join(texts)
        ok = rev.verify_roundtrip(text)
        ratio = rev.compression_ratio(text)
        return [], {"roundtrip_exact": 1.0 if ok else 0.0, "ratio": round(ratio, 6), "verified": ok}

    return {
        "compress": ("text", a_compress),
        "quality": ("text", a_quality),
        "hierarchical": ("text", a_hier),
        "code": ("structure", a_code),
        "doc": ("structure", a_doc),
        "data": ("structure", a_data),
        "reversible": ("lossless", a_rev),
    }


def _score_for(track: str, module: str, texts: Sequence[str], kept: List[str],
               metrics: Dict[str, Any]) -> Tuple[str, float, int, int]:
    """返回 (score_kind, score, original, kept_count)。"""
    if track == "text":
        f = fidelity(texts, kept)
        return "unit-fidelity", f, len(texts), len(kept)
    if module == "code":
        return "symbol-retention", metrics["symbol_retention"], 3, metrics["symbols"]
    if module == "doc":
        return "heading-retention", metrics["heading_retention"], 3, metrics["headings"]
    if module == "data":
        return "type-fidelity", metrics["type_fidelity"], metrics["total_fields"], metrics["kept_fields"]
    # lossless
    return "exact-roundtrip", metrics["roundtrip_exact"], 1, 1 if metrics["roundtrip_exact"] else 0


def run_suite(base_dir: str, corpus: Sequence[str] | None = None,
              budgets: Sequence[int] = (2, 3, 4)) -> Run:
    """端到端跑一轮：真实加载 → 逐模块调用 → 跑两次确定性校验 → 承诺。"""
    corpus = list(corpus) if corpus is not None else list(DEFAULT_CORPUS)
    if len(corpus) < max(budgets):
        raise ValueError("corpus smaller than largest budget")
    adapters = _build_adapters(base_dir)
    fp = corpus_fingerprint(corpus)
    results: List[Result] = []
    for name, (track, adapter) in adapters.items():
        for budget in budgets:
            kept1, m1 = adapter(corpus, budget)
            kept2, m2 = adapter(corpus, budget)
            deterministic = (kept1 == kept2 and m1 == m2)
            kind, score, original, kept_n = _score_for(track, name, corpus, kept1, m1)
            results.append(Result(
                module=name, track=track, case="default", budget=budget,
                score_kind=kind, score=score, original=original, kept=kept_n,
                reduction=(1 - kept_n / original) if original else 0.0,
                metrics=m1, deterministic=deterministic,
            ))
    return Run(SUITE_VERSION, fp, list(budgets), results,
               compute_commitment(SUITE_VERSION, fp, budgets, results))


def reproduce(run: Run, base_dir: str) -> Run:
    """用同样语料/预算重跑，得到可复算的承诺（用于独立复现）。"""
    return run_suite(base_dir, DEFAULT_CORPUS, run.budgets)


def verify(run: Run) -> bool:
    return run.verify()


def compare_table(run: Run) -> str:
    """真实 Markdown 对比表：按 track + budget 分组，同口径内排序。"""
    lines = ["| 模块 | track | budget | 口径 | 分数 | 原始 | 保留 | 压缩率 | 确定性 |",
             "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for budget in run.budgets:
        rows = [r for r in run.results if r.budget == budget]
        rows = sorted(rows, key=lambda r: (r.track, -r.score))
        for r in rows:
            lines.append(
                f"| {r.module} | {r.track} | {r.budget} | {r.score_kind} | "
                f"{r.score:.4f} | {r.original} | {r.kept} | {r.reduction:.4f} | "
                f"{'Y' if r.deterministic else 'N'} |"
            )
    return "\n".join(lines)


def tamper(run: Run, module: str, budget: int, new_score: float) -> Run:
    """反向验证用：篡改某结果分数，返回承诺不再成立的新 Run。"""
    import copy
    bad = copy.deepcopy(run)
    for r in bad.results:
        if r.module == module and r.budget == budget:
            r.score = new_score
            break
    return bad
