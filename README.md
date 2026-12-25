<div align="center"><img src="https://raw.githubusercontent.com/axima-io/.github/main/assets/axima-logo.png" width="100" alt="Axima"></div>

# Axima-CORE · 核心技术与计算机基础

可验证确定性压缩核心 + 完整计算机基础（数据结构/算法/系统/数学/表示/并发/分布式/安全）。

Verifiable deterministic compression core plus full CS fundamentals.

## 范围 / Scope

核心技术（Flux/CJK/CLI/RAG/SPEC/compress*）与计算机基础（compiler/db/os/net/vm/fs/graph/search/ds/info/linalg/stats/crypto/crdt/consensus/conc 等）。

**模块数**：51 ｜ **测试文件**：99 ｜ **逐条 PASS**：603

## 用途与边界 / Use & limits

**可以用来做**：作为库导入或运行测试做算法验证；核心技术模块可用于压缩/检索/验证，CS 基础模块用于教学与可复现计算。

**不能 / 不适合**：不是生产级数据库/OS/密码库/网络栈；多数为教学与可验证性基础设施，随机算法固定 seed 可复现但不保证全局最优。

## 模块清单 / Modules

| 模块 | 测试文件 | 逐条 PASS |
|---|---:|---:|
| `axima-agent` | 1 | 1 |
| `axima-audit` | 2 | 12 |
| `axima-automata` | 2 | 13 |
| `axima-benchmark` | 2 | 12 |
| `axima-bpe` | 2 | 12 |
| `axima-cjk` | 1 | 10 |
| `axima-cli` | 1 | 9 |
| `axima-cmp-bench` | 2 | 10 |
| `axima-compiler` | 2 | 12 |
| `axima-compress` | 2 | 15 |
| `axima-compress-code` | 2 | 11 |
| `axima-compress-data` | 2 | 10 |
| `axima-compress-doc` | 2 | 10 |
| `axima-compress-quality` | 2 | 11 |
| `axima-conc` | 2 | 7 |
| `axima-consensus` | 2 | 7 |
| `axima-corpus` | 2 | 12 |
| `axima-crdt` | 2 | 10 |
| `axima-cron` | 2 | 9 |
| `axima-crypto` | 2 | 9 |
| `axima-db` | 2 | 14 |
| `axima-diff` | 2 | 13 |
| `axima-ds` | 2 | 13 |
| `axima-encode` | 2 | 7 |
| `axima-fs` | 2 | 7 |
| `axima-graph` | 2 | 7 |
| `axima-hierarchical` | 2 | 11 |
| `axima-image` | 2 | 7 |
| `axima-info` | 2 | 14 |
| `axima-kb` | 2 | 13 |
| `axima-linalg` | 2 | 12 |
| `axima-mcp` | 1 | 9 |
| `axima-net` | 2 | 8 |
| `axima-opt` | 2 | 14 |
| `axima-os` | 4 | 29 |
| `axima-parse` | 2 | 8 |
| `axima-proof` | 2 | 17 |
| `axima-rag` | 1 | 10 |
| `axima-rate-distortion` | 2 | 10 |
| `axima-receipt` | 2 | 56 |
| `axima-reversible` | 2 | 12 |
| `axima-search` | 2 | 8 |
| `axima-standard` | 2 | 16 |
| `axima-stats` | 2 | 7 |
| `axima-stream` | 2 | 11 |
| `axima-suite` | 2 | 13 |
| `axima-surprisal-prune` | 2 | 11 |
| `axima-verify` | 2 | 11 |
| `axima-viz` | 2 | 10 |
| `axima-vm` | 2 | 9 |
| `axima-workflow` | 2 | 14 |

## 测试数据 / Test data

每个测试测什么、每个数字代表什么、能用来做什么、不能用来做什么，见 [TEST_DATA.md](TEST_DATA.md)。

## 免费 / Free

Axima 全系列完全免费。

## 许可 / License

MIT © 2026 alanchan-io
