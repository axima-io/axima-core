# axima-suite 真实实测数据

> 全部数字由 `python test_suite.py` / `suite.run_suite('..')` 真实运行得出，无杜撰。运行状态：9 算法测试 + 4 集成测试全过，一致 0 失败。

## 运行环境与方法
- 命令：`suite.run_suite('..')`，budgets = [2, 3, 4]，语料 = DEFAULT_CORPUS（8 句真实 Axima 工作句子）。
- 7 个真实兄弟模块经 importlib 从源文件加载后调用（非 mock）：compress / compress-quality / hierarchical / compress-code / compress-doc / compress-data / reversible。
- 每个适配器跑**两次**比对 kept 与 metrics，全部 `deterministic=True`。

## 固定语料指纹（顺序无关）
```
corpus_fp = 45fbd1275192b57ceb6f5d10a76855a4311f0412996619fd05bdcda647884f05
```

## 整轮承诺（规范化 JSON 的 SHA-256）
```
commitment = c0e45d8f21d7e00edb8dd578b4dfd9ec5c7ae7622cd68c3523eabd7c8ee5fc68
```
- `verify(run) = True`
- 重跑 `reproduce()` 承诺一致（同一指纹）
- 反向验证：篡改任一结果分数 / 改语料指纹 → `verify=False`（实测通过）
- 换语料（DEFAULT + 1 句）→ 承诺不同（实测通过）

## 对比表（真实数字）

| 模块 | track | budget | 口径 | 分数 | 原始 | 保留 | 压缩率 | 确定性 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| compress | text | 2 | unit-fidelity | 0.361880 | 8 | 2 | 0.750000 | Y |
| quality | text | 2 | unit-fidelity | 0.336930 | 8 | 2 | 0.750000 | Y |
| hierarchical | text | 2 | unit-fidelity | 0.361880 | 8 | 2 | 0.750000 | Y |
| code | structure | 2 | symbol-retention | 1.000000 | 3 | 3 | 0.000000 | Y |
| doc | structure | 2 | heading-retention | 1.000000 | 3 | 3 | 0.000000 | Y |
| data | structure | 2 | type-fidelity | 1.000000 | 6 | 2 | 0.666667 | Y |
| reversible | lossless | 2 | exact-roundtrip | 1.000000 | 1 | 1 | 0.000000 | Y |
| compress | text | 3 | unit-fidelity | 0.481324 | 8 | 3 | 0.625000 | Y |
| quality | text | 3 | unit-fidelity | 0.463914 | 8 | 3 | 0.625000 | Y |
| hierarchical | text | 3 | unit-fidelity | 0.481324 | 8 | 3 | 0.625000 | Y |
| code | structure | 3 | symbol-retention | 1.000000 | 3 | 3 | 0.000000 | Y |
| doc | structure | 3 | heading-retention | 1.000000 | 3 | 3 | 0.000000 | Y |
| data | structure | 3 | type-fidelity | 1.000000 | 6 | 3 | 0.500000 | Y |
| reversible | lossless | 3 | exact-roundtrip | 1.000000 | 1 | 1 | 0.000000 | Y |
| compress | text | 4 | unit-fidelity | 0.603100 | 8 | 4 | 0.500000 | Y |
| quality | text | 4 | unit-fidelity | 0.601562 | 8 | 4 | 0.500000 | Y |
| hierarchical | text | 4 | unit-fidelity | 0.603100 | 8 | 4 | 0.500000 | Y |
| code | structure | 4 | symbol-retention | 1.000000 | 3 | 3 | 0.000000 | Y |
| doc | structure | 4 | heading-retention | 1.000000 | 3 | 3 | 0.000000 | Y |
| data | structure | 4 | type-fidelity | 1.000000 | 6 | 4 | 0.333333 | Y |
| reversible | lossless | 4 | exact-roundtrip | 1.000000 | 1 | 1 | 0.000000 | Y |

## 诚实解读（限制）
- **text 轨三条同口径可比**：budget 越大保真越高（2→4：compress 0.362→0.603，quality 0.337→0.602，hierarchical 0.362→0.603）；这是小语料（8 句）上的单元覆盖保真，不是语义理解。
- **结构轨三模块分数 1.0**：指在各自样例上「符号/标题/类型全保留」的验证通过，不是「压缩得好」；code/doc 的 `reduction=0` 是因为样例小、骨架保留了全部行数——如实写出，不美化。
- **lossless 轨**：reversible 逐字 roundtrip 通过，无压缩率优势（样例短，字典开销）。
- **跨轨不可比**：text 的 0.603 与 structure 的 1.0 口径不同，禁止据此说「code 比 compress 好」。每条结果带 `score_kind` 明示口径，只同口径排序。
- **语料规模小**：8 句、budget 2-4，仅用于可复现演示，非学术级 benchmark。

## 集成实测
- CLI：`suite-run` / `suite-verify` / `suite-reproduce` 注册成功，`discover()` 在 PARENT 下发现 `suite-run`；`suite-run` 输出 verify=True、21 结果、7 模块。
- MCP：`suite_run` / `suite_verify` / `suite_reproduce` 经标准 `tools/call` 调用，返回合法 JSON，verify/reproducible 均 True。
