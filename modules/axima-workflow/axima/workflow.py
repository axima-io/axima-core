"""可验证工作流引擎 / Verifiable workflow engine.

每一步执行后产生一条 receipt（凭证），用 hash 链串起来：绑定步骤 id、输入/
输出状态指纹、执行状态、上一条凭证的 hash。任一步失败则倒序调用补偿函数
（compensate）回滚，回滚本身也写凭证。整条链可 verify（篡改即断链）、可
replay（同输入同结果）。

与同系列区分：
- axima-agent-flow 负责顺序执行 + 检查点续跑，但无凭证、无回滚；
- axima-agent-plan 负责拓扑排序，不执行；
- axima-os/scheduler 负责策略选步 + 上下文预算；
- proof 证明压缩数字、audit 证明 Agent 行为历史；
- 本模块证明「工作流每一步的执行与回滚不可篡改」，补原子性与可验证缺口。

纯标准库 / Standard library only.
"""

from __future__ import annotations

import copy
import hashlib
import json
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional

GENESIS = "0" * 64


class WorkflowError(RuntimeError):
    """工作流错误（未知步骤、重复 id、注入失败等）。"""


def _sha(obj: Any) -> str:
    canonical = json.dumps(
        obj, ensure_ascii=False, sort_keys=True,
        separators=(",", ":"), default=str,
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _receipt_hash(
    index: int, step_id: str, status: str, prev_hash: str,
    input_fp: str, output_fp: str, payload: Any,
) -> str:
    return _sha({
        "index": index, "step_id": step_id, "status": status,
        "prev_hash": prev_hash, "input_fp": input_fp,
        "output_fp": output_fp, "payload": payload,
    })


@dataclass
class Receipt:
    """单步凭证 / A single execution receipt."""

    index: int
    step_id: str
    status: str          # done | failed | rolled_back | rollback_failed | no_compensation
    prev_hash: str
    input_fp: str
    output_fp: str
    payload: Any
    hash: str

    def to_dict(self) -> dict:
        return {
            "index": self.index, "step_id": self.step_id, "status": self.status,
            "prev_hash": self.prev_hash, "input_fp": self.input_fp,
            "output_fp": self.output_fp, "payload": self.payload, "hash": self.hash,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Receipt":
        return cls(
            index=int(data["index"]), step_id=str(data["step_id"]),
            status=str(data["status"]), prev_hash=str(data["prev_hash"]),
            input_fp=str(data["input_fp"]), output_fp=str(data["output_fp"]),
            payload=data.get("payload"), hash=str(data["hash"]),
        )


@dataclass
class Step:
    """一个可执行步骤 / An executable step."""

    id: str
    action: Callable[[Dict[str, Any]], Any]
    compensate: Optional[Callable[[Dict[str, Any]], None]] = None


@dataclass
class WorkflowResult:
    """一次运行的完整结果 / Full result of one run."""

    name: str
    receipts: List[Receipt]
    head: str
    success: bool
    fail_at: Optional[str]
    final_context: Dict[str, Any]

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "receipts": [r.to_dict() for r in self.receipts],
            "head": self.head, "success": self.success,
            "fail_at": self.fail_at, "final_context": self.final_context,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "WorkflowResult":
        return cls(
            name=str(data["name"]),
            receipts=[Receipt.from_dict(r) for r in data.get("receipts", [])],
            head=str(data["head"]), success=bool(data["success"]),
            fail_at=data.get("fail_at"),
            final_context=dict(data.get("final_context", {})),
        )

    def commitment(self) -> str:
        return _sha({
            "name": self.name, "head": self.head, "success": self.success,
            "fail_at": self.fail_at, "final_context": self.final_context,
        })


class Workflow:
    """可验证 + 可回滚的工作流 / A verifiable, rollback-capable workflow."""

    def __init__(self, name: str) -> None:
        self.name = name
        self._steps: List[Step] = []
        self._ids: set = set()

    def add(self, step_id: str, action, compensate=None) -> "Workflow":
        """注册步骤（id 不可重复）。"""
        if step_id in self._ids:
            raise WorkflowError(f"duplicate step id: {step_id}")
        self._ids.add(step_id)
        self._steps.append(Step(step_id, action, compensate))
        return self

    @property
    def step_ids(self) -> List[str]:
        return [s.id for s in self._steps]

    def _append(self, receipts, prev, step_id, status, in_fp, out_fp, payload) -> Receipt:
        r = Receipt(
            index=len(receipts), step_id=step_id, status=status,
            prev_hash=prev, input_fp=in_fp, output_fp=out_fp, payload=payload,
            hash=_receipt_hash(len(receipts), step_id, status, prev, in_fp, out_fp, payload),
        )
        receipts.append(r)
        return r

    def run(
        self, context: Optional[Dict[str, Any]] = None,
        fail_at: Optional[str] = None,
    ) -> WorkflowResult:
        """执行工作流。

        每步成功写 done 凭证；失败写 failed 凭证，然后倒序对已完成步骤调用
        compensate 回滚，每步回滚也写凭证。``fail_at`` 用于真实注入失败测试。
        """
        if fail_at is not None and fail_at not in self._ids:
            raise WorkflowError(f"unknown fail_at step: {fail_at}")
        ctx: Dict[str, Any] = copy.deepcopy(context or {})
        receipts: List[Receipt] = []
        prev = GENESIS
        done: List[Step] = []
        success = True

        for step in self._steps:
            in_fp = _sha(ctx)
            if fail_at == step.id:
                out_fp = _sha(ctx)
                r = self._append(receipts, prev, step.id, "failed", in_fp, out_fp,
                                 {"error": f"injected failure at {step.id}"})
                prev = r.hash
                success = False
                break
            try:
                out = step.action(ctx)
                out_fp = _sha(ctx)
                r = self._append(receipts, prev, step.id, "done", in_fp, out_fp,
                                 {"result": out})
            except Exception as exc:  # 表面化为凭证，不崩溃
                out_fp = _sha(ctx)
                r = self._append(receipts, prev, step.id, "failed", in_fp, out_fp,
                                 {"error": str(exc)})
                prev = r.hash
                success = False
                break
            prev = r.hash
            done.append(step)

        # 失败 → 倒序回滚（含回滚凭证）
        if not success:
            for step in reversed(done):
                rb_in = _sha(ctx)
                if step.compensate is None:
                    status = "no_compensation"
                else:
                    try:
                        step.compensate(ctx)
                        status = "rolled_back"
                    except Exception as exc:
                        status = "rollback_failed"
                rb_out = _sha(ctx)
                r = self._append(receipts, prev, f"rollback:{step.id}", status,
                                 rb_in, rb_out, {})
                prev = r.hash

        return WorkflowResult(self.name, receipts, prev, success, fail_at, ctx)


def verify(result: WorkflowResult) -> bool:
    """验证 hash 链：index 连续、prev_hash 衔接、每条 hash 重算一致、head 匹配。"""
    prev = GENESIS
    for i, r in enumerate(result.receipts):
        if r.index != i:
            return False
        if r.prev_hash != prev:
            return False
        expect = _receipt_hash(
            r.index, r.step_id, r.status, r.prev_hash,
            r.input_fp, r.output_fp, r.payload,
        )
        if r.hash != expect:
            return False
        prev = r.hash
    return prev == result.head


def replay(workflow: Workflow, result: WorkflowResult) -> bool:
    """同输入重放，比较承诺与凭证链是否一致。"""
    again = workflow.run(context={}, fail_at=result.fail_at)
    return (
        again.commitment() == result.commitment()
        and [r.to_dict() for r in again.receipts] == [r.to_dict() for r in result.receipts]
        and verify(again)
    )


def tamper(result: WorkflowResult, index: int, new_status: str) -> WorkflowResult:
    """反向验证用：改某条凭证状态但保留原 hash，verify 必失败。"""
    bad = copy.deepcopy(result)
    bad.receipts[index].status = new_status
    return bad


def demo_workflow() -> Workflow:
    """真实内置示例：build → verify → publish 三段发布流水线。"""
    return (
        Workflow("release-pipeline")
        .add("build", lambda c: c.update({"built": True}) or "artifact",
             lambda c: c.pop("built", None))
        .add("verify", lambda c: c.update({"verified": c.get("built", False)}) or True,
             lambda c: c.pop("verified", None))
        .add("publish", lambda c: c.update({"published": True}) or "live",
             lambda c: c.pop("published", None))
    )
