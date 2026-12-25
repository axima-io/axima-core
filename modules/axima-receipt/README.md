# axima-receipt · 统一可验证收据

把散落在 `axima-compress`、`axima-standard`、`axima-proof`、`axima-audit` 的「可验证」结果，收成**一张可携带、可独立复核的 `receipt.json`**：一个 sha256 承诺绑定全部字段；改任何一处都会被检出。

Unify Axima's verifiable outputs into one portable, independently verifiable `receipt.json`. Pure standard library, zero sibling imports.

## 收据结构 / Schema `axima.receipt/1.0`

```json
{
  "schema": "axima.receipt/1.0",
  "created_at": "2026-12-25T07:00:03Z",
  "producer": {"name": "axima-receipt", "version": "0.1.0"},
  "compression": {
    "engine": "axima-compress/FluxCompressor",
    "source_sha256": "…", "output_sha256": "…",
    "source_chars": 206, "output_chars": 100,
    "kept": 6, "dropped": 6, "coverage": 0.5, "fidelity": 0.6401
  },
  "certificate": {"grade": "C", "coverage": 0.5, "min_coverage": 0.0, "passed": true},
  "evidence": {"items": [{"corpus_fp": "…", "algorithm_fp": "…", "metrics": {}, "commitment": "…", "previous": "", "chain_hash": "…"}], "chain_head": "…"},
  "audit": {"events": [{"seq": 1, "actor": "agent", "action": "compress", "detail": "…", "timestamp": "…", "result": "ok", "previous": "", "event_hash": "…"}], "head": "…"},
  "commitment": "整张收据（除本字段）的规范化 sha256"
}
```

复核规则（与各源模块完全一致）：

- `commitment = sha256(canonical(receipt 去掉 commitment))`
- `coverage = round(kept / (kept + dropped), 6)`
- 等级阈值 `A≥0.9, B≥0.7, C≥0.5, D≥0.0`；`passed = coverage >= min_coverage`
- 证据：`commitment = sha256(canonical({corpus, algorithm, source, metrics(6 位小数)}))`；`chain_hash = sha256(previous + "|" + commitment)`
- 审计：`event_hash = sha256(canonical({seq, actor, action, detail, timestamp, result, previous}))`，`seq` 从 1 递增

## 用法 / Usage

```python
from receipt import build_compression, build_receipt, verify_receipt

comp = build_compression("axima-compress/FluxCompressor", source_text, output_text,
                         kept=6, dropped=6, fidelity=0.6401)
receipt = build_receipt(comp, evidence=[...], audit=[...])   # 省略证书时按覆盖率自动颁发
report = verify_receipt(receipt, source_text=source_text, output_text=output_text)
print(report.ok, [c.name for c in report.failed])
```

独立命令行（只需本目录，无需安装任何 Axima 模块）：

```bash
python axima/receipt.py verify receipt.json --source src.txt --output out.txt
python axima/receipt.py verify receipt.json --json      # 机器可读，退出码 0/1
python axima/receipt.py inspect receipt.json
```

作为 `axima-cli` 插件：`receipt-verify <file> [--source S] [--output O] [--json]`、`receipt-inspect <file>`。
作为 MCP 工具：`receipt_verify`、`receipt_inspect`。

## 复核项目 / What is verified

| 检查 | 说明 |
|---|---|
| `schema` | 必须为 `axima.receipt/1.0` |
| `commitment` | 整张收据重新计算 sha256 必须一致 |
| `coverage_formula` | `kept/(kept+dropped)` 与声明值一致（±1e-6） |
| `source_fingerprint` / `output_fingerprint` | 传入原文/输出文本时重算 sha256 |
| `source_chars` / `output_chars` | 与传入文本长度一致 |
| `certificate_grade` / `certificate_passed` | 等级与通过标志符合评分规范 |
| `certificate_matches_compression` | 证书覆盖率 = 压缩段覆盖率 |
| `evidence_chain` / `evidence_head` | 逐条重算 commitment、previous 链接、chain_hash 与链头 |
| `audit_chain` / `audit_head` | seq 连续、previous 链接、逐条 event_hash 与链头 |

## 边界 / Limits

- 这是**完整性 + 一致性**验证：证明「收据没被改、数字与公式/指纹自洽」，**不是**对压缩质量或算法优越性的证明。
- 证据链的 `corpus_fp` / `algorithm_fp` 只被当作已声明值参与哈希，本模块不重跑基准。
- 没有公钥签名（与 `axima-crypto` 的边界一致：HMAC 为对称，无私钥体系）；收据防篡改依赖 sha256 承诺，不防「整张伪造」——伪造者可以自签一张自洽的收据，需配合外部信任锚（发布渠道、公钥）才可防。
- 纯标准库、零依赖、确定性输出。

## 许可 / License

MIT © 2026 Alan Chan
