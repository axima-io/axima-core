# axima-receipt 测试数据说明 / Test Data

> 全部数字来自本目录 `python test_receipt.py` 与 `python test_integration.py` 实际运行采集。

## 总览（实测）

| 指标 | 实测值 |
|---|---:|
| 测试文件 | 2（`test_receipt.py` / `test_integration.py`） |
| 逐条 PASS | 见 `python test_receipt.py` 与 `python test_integration.py` 末行输出 |
| 失败 | 0 |
| 依赖 | 仅 Python 标准库（无需 Pillow、无需任何 Axima 兄弟模块） |

## 每个测试测什么

- **`test_receipt.py`**：规范化 JSON 与等级阈值；压缩段指纹/字数/覆盖率；收据构建与承诺自洽；篡改 `fidelity` / 证书等级 / 证据 metrics / previous / 链头 / 审计 detail / seq / 链头 / schema 均被检出；数字与公式不符（即便重新签名）被 `coverage_formula` 与 `certificate_matches_compression` 检出；缺段收据给出明确失败项；metrics 6 位小数取整口径。
- **`test_integration.py`**：用真实 E2E 数字（206 token → 100 token、kept=6/dropped=6、fidelity=0.6401、等级 C）组装收据 → JSON 往返复核通过；独立 CLI `python axima/receipt.py verify`（带 `--source/--output` 与 `--json`）退出码 0，篡改后退出码 1；`inspect` 摘要；`axima-cli` 插件注册与 `receipt-verify` 返回 0；MCP handler `receipt_verify` / `receipt_inspect` 正常返回。

## 能用来做什么

- 证明一张 `receipt.json` 自洽且未被改动；
- 证明压缩输出与原文的 sha256 / 字数 / 覆盖率公式一致；
- 证明证据链与审计链逐条可重算、改任何一条会断链。

## 不能用来做什么（诚实边界）

- 不能证明压缩算法「更好」或保真度数字「真实测出来」——`corpus_fp`/`algorithm_fp` 只作为声明值参与哈希；
- 不能防整张伪造（无私钥签名；自洽的伪造收据可以通过本模块校验）；
- 不能替代对测量过程的审计：要防「数字造假」需回到 `axima-proof` 的 `measure_and_commit` 与外部信任锚。
