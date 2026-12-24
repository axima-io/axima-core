"""分布式共识模拟 / Distributed consensus simulation (Raft-lite).

确定性 Raft 风格领导人选举与复制日志：任期、投票多数派、日志追加、
提交。纯标准库单线程模拟，可验证、可复现，非生产分布式系统。
Deterministic Raft-style leader election and replicated log: terms, majority
votes, append entries, commit. Single-thread simulation, verifiable.

标准库实现，零重依赖 / Standard library only, no heavy deps.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class LogEntry:
    """一条复制日志 / A replicated log entry."""

    term: int
    command: Any


@dataclass
class Node:
    """共识节点 / A consensus node."""

    id: str
    term: int = 0
    voted_for: Optional[str] = None
    leader: Optional[str] = None
    log: List[LogEntry] = field(default_factory=list)
    commit_index: int = 0

    def to_dict(self) -> Dict[str, Any]:
        return {"id": self.id, "term": self.term, "voted_for": self.voted_for,
                "leader": self.leader, "log": [(e.term, e.command) for e in self.log],
                "commit_index": self.commit_index}


@dataclass
class Campaign:
    """一次选举结果 / Result of an election."""

    term: int
    leader: Optional[str]
    votes: Dict[str, str]  # voter -> candidate

    @property
    def won(self) -> bool:
        return self.leader is not None


class Cluster:
    """共识集群 / Consensus cluster."""

    def __init__(self, node_ids: List[str]) -> None:
        if not node_ids:
            raise ValueError("need at least one node")
        self.nodes: Dict[str, Node] = {nid: Node(nid) for nid in node_ids}

    @property
    def majority(self) -> int:
        return len(self.nodes) // 2 + 1

    def elect(self, candidate_id: str) -> Campaign:
        """发起选举，多数派胜出 / Run an election; majority wins."""
        if candidate_id not in self.nodes:
            raise ValueError("unknown candidate")
        cand = self.nodes[candidate_id]
        cand.term += 1
        term = cand.term
        cand.voted_for = candidate_id
        votes: Dict[str, str] = {candidate_id: candidate_id}
        for nid, node in self.nodes.items():
            if nid == candidate_id:
                continue
            if node.term < term:
                node.term = term
                node.voted_for = candidate_id
                votes[nid] = candidate_id
        leader = candidate_id if len(votes) >= self.majority else None
        for node in self.nodes.values():
            node.leader = leader
        return Campaign(term, leader, votes)

    def replicate(self, command: Any) -> bool:
        """领导人追加日志并在多数派复制后提交 / Leader appends & commits on majority."""
        leader = next((n for n in self.nodes.values() if n.id == n.leader), None)
        if leader is None:
            return False
        entry = LogEntry(leader.term, command)
        acks = 1  # leader 自身
        for node in self.nodes.values():
            if node.id == leader.id:
                node.log.append(LogEntry(entry.term, entry.command))
            elif node.leader == leader.id:
                node.log.append(LogEntry(entry.term, entry.command))
                acks += 1
        if acks >= self.majority:
            for node in self.nodes.values():
                if node.leader == leader.id:
                    node.commit_index = len(node.log)
            return True
        return False

    def committed_commands(self) -> List[Any]:
        """返回达成共识（已提交）的命令 / Return committed commands."""
        leader = next((n for n in self.nodes.values() if n.id == n.leader), None)
        if leader is None:
            return []
        return [e.command for e in leader.log[:leader.commit_index]]
