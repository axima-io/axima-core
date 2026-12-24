# axima-os 实测数据 / Measured Data

> 全部数字由本模块真实运行得出，非编造。运行命令在文末。

## 1. 接到真实 Agent 工作流调度（核心实测）

将本轮做过的 **16 个模块 × 3 步（test → integ → commit）+ full_retest/umbrella/push** 组成真实任务 DAG，放入调度器：

| 指标 | 实测值 |
|---|---|
| 任务总数 | **51** |
| 模块数 | **16** |
| 依赖约束验证（fcfs/sjf/priority 全部） | **True** |
| test < integ < commit 链（16 模块全过） | **True** |
| full_retest/umbrella/push 在所有 commit 之后 | **True** |

### 三种策略嘅真实执行顺序（前 10 步）

| 策略 | 顺序（前 10） |
|---|---|
| **fcfs**（按 id） | `test_audit, integ_audit, commit_audit, test_benchmark, integ_benchmark, commit_benchmark, test_bpe, integ_bpe, commit_bpe, test_compiler` |
| **sjf**（按 cost） | `test_audit, integ_audit, commit_audit, test_benchmark, integ_benchmark, commit_benchmark, test_bpe, integ_bpe, commit_bpe, test_compiler` |
| **priority**（按 priority） | `test_audit, test_benchmark, test_bpe, test_compiler, test_compress, test_db, test_diff, test_ds, test_info, test_kb` |

说明：fcfs/sjf 喺呢个 DAG 顺序相同（因为每模块内 test cost=3、integ=2、commit=1 天然由小到大，且依赖链限制），priority 明显不同（先跑晒所有 `test_*` 因为 priority=1 最高）。三种策略都满足依赖约束。

### 尾部顺序（三种策略相同）

`integ_standard, commit_standard, full_retest, umbrella, push` —— 关键：full_retest 喺所有 commit 之后，umbrella 喺 full_retest 之后，push 最后。

## 2. 策略选择差异（toy DAG 验证策略真系唔同）

read 后 a/b/c 三个都就绪：

| 策略 | 第二步选谁 | 原因 |
|---|---|---|
| fcfs | `a` | id 字母序最小 |
| sjf | `c` | cost=1 最小 |
| priority | `b` | priority=1 最高 |

三种策略验证全部 True，顺序各不同：`fcfs=[read,a,b,c]`、`sjf=[read,c,b,a]`、`priority=[read,b,c,a]`。

## 3. 上下文窗口预算分配（真实数据）

| 来源 | 分配 token | 结果 |
|---|---|---|
| memory | 200 | ✓ |
| retrieval | 400 | ✓ |
| tools | 300 | ✓ |
| **合计** | **900 / 1000** | free=100, valid=True |

超额测试：window=100 时先分 80 畀 memory，再分 50 畀 tools → **拒绝**（唔会超窗口）。

## 4. 内存分配不变量（首次/最佳/最坏适应）

三种策略喺 100 字节上分配 20/30/15 再释放 30：

| 策略 | 分配后 valid | 碎片数 | 释放后 valid | 碎片数 |
|---|---|---|---|---|
| first | True | 1 | True | 2 |
| best | True | 1 | True | 2 |
| worst | True | 1 | True | 2 |

## 复现命令

```bash
cd axima-os
python test_real_workflow.py   # 第1节：51 任务真实 DAG 调度
python test_scheduler.py       # 第2、3节：策略差异 + 预算
python test_os.py              # 第4节：内存不变量 + 调度基础
```

所有数据实时打印喺测试输出，可独立复算。
