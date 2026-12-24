# axima-workflow 真实实测数据

> 全部数字由 `python test_workflow.py` / `python test_integration.py` 真实运行得出，无杜撰。10 算法测试 + 4 集成测试全过，0 失败。

## 成功路径（build → verify → publish）
```
success = True
receipts = 3，全部 status=done
step_ids = [build, verify, publish]
final_context = {built: True, verified: True, published: True}
verify = True
commitment = 91996e4b3f97757a...
```

## 失败回滚路径（fail_at=publish）
```
success = False
receipts = 5
statuses = [done, done, failed, rolled_back, rolled_back]
step_ids  = [build, verify, publish, rollback:verify, rollback:build]
final_context = {}   ← 倒序回滚后回到初始状态（原子性）
verify = True
```

## 反向验证（篡改即断链，全部实测 False）
| 篡改方式 | verify 结果 |
| --- | --- |
| 改某条 receipt 的 status | False |
| 改某条 receipt 的 payload | False |
| 改某条 receipt 的 prev_hash | False |
| 删除一条 receipt | False |
| 原始未篡改的链 | True |

## 其他真实性质
- `replay()`：同输入重放，凭证链与承诺一致 → True。
- JSON roundtrip（`to_dict`/`from_dict`）：承诺一致、链有效 → True。
- 不同初始上下文 → 不同 commitment（承诺绑定上下文）。
- 补偿函数抛错 → 记录 `rollback_failed` 状态，链仍有效（诚实记录失败，不掩饰）。
- 重复 step id / 未知 fail_at → 抛 `WorkflowError`。

## 集成实测
- CLI：`wf-run` / `wf-fail` / `wf-verify` 注册成功，`discover()` 发现 `wf-run`；`wf-fail publish` 输出 final_context={}。
- MCP：`wf_run` / `wf_fail` / `wf_verify` 经标准 `tools/call` 调用，返回合法 JSON，verify 均 True。

## 诚实边界
- 这是**教学/轻量**可验证工作流引擎：内存态执行，补偿函数由调用方提供（框架不保证补偿语义正确，只保证「调用并记为凭证」）。
- 上下文指纹用 JSON 规范化哈希，绑定的是可序列化状态；函数副作用（网络/文件）不在指纹内。
- hash 链保证「凭证未被篡改 + 执行顺序可追溯」，不保证「步骤逻辑本身正确」。
