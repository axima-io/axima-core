"""Axima MCP Server · 把 Axima 模块能力暴露给 Claude/其它 Agent.

用纯标准库实现 MCP（Model Context Protocol）的 stdio JSON-RPC 子集：
initialize / tools/list / tools/call。工具由注册时提供，不执行任意代码。

A minimal MCP stdio JSON-RPC server (initialize / tools/list / tools/call)
implemented with the standard library. Tools are supplied at registration
time; no arbitrary code is executed.

标准库实现，零重依赖 / Standard library only, no heavy deps.
"""

from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional

VERSION = "0.1.0"
PROTOCOL_VERSION = "2024-11-05"

ToolHandler = Callable[[Dict[str, Any]], Any]


@dataclass
class Tool:
    """一个 MCP 工具 / An MCP tool."""

    name: str
    description: str
    input_schema: Dict[str, Any]
    handler: ToolHandler

    def to_dict(self) -> Dict[str, Any]:
        """转为 MCP tools/list 格式 / Convert to MCP tools/list shape."""
        return {
            "name": self.name,
            "description": self.description,
            "inputSchema": self.input_schema,
        }


class MCPServer:
    """MCP stdio 服务器 / MCP stdio server."""

    def __init__(self, name: str = "axima", version: str = VERSION) -> None:
        self.name = name
        self.version = version
        self._tools: Dict[str, Tool] = {}

    def register(self, tool: Tool) -> Tool:
        """注册工具；同名覆盖 / Register a tool; duplicate name overwrites."""
        self._tools[tool.name] = tool
        return tool

    @property
    def tools(self) -> List[Tool]:
        """所有工具（按名排序）/ All tools (sorted by name)."""
        return [self._tools[k] for k in sorted(self._tools)]

    def handle(self, message: Dict[str, Any]) -> Dict[str, Any]:
        """处理一条 JSON-RPC 消息 / Handle one JSON-RPC message."""
        method = message.get("method", "")
        msg_id = message.get("id")
        params = message.get("params") or {}

        if method == "initialize":
            return self._result(msg_id, {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {}},
                "serverInfo": {"name": self.name, "version": self.version},
            })
        if method == "tools/list":
            return self._result(msg_id, {"tools": [t.to_dict() for t in self.tools]})
        if method == "tools/call":
            return self._call_tool(msg_id, params)
        if method == "notifications/initialized":
            # 通知无需响应 / Notification needs no response.
            return {}
        return self._error(msg_id, -32601, f"Method not found: {method}")

    def _call_tool(self, msg_id: Any, params: Dict[str, Any]) -> Dict[str, Any]:
        name = params.get("name", "")
        if name not in self._tools:
            return self._error(msg_id, -32602, f"Unknown tool: {name}")
        tool = self._tools[name]
        arguments = params.get("arguments") or {}
        try:
            result = tool.handler(arguments)
            return self._result(msg_id, {
                "content": [{"type": "text", "text": str(result)}],
            })
        except Exception as exc:  # noqa: BLE001 - surface tool errors as MCP results
            return self._result(msg_id, {
                "content": [{"type": "text", "text": f"Error: {exc}"}],
                "isError": True,
            })

    @staticmethod
    def _result(msg_id: Any, result: Dict[str, Any]) -> Dict[str, Any]:
        return {"jsonrpc": "2.0", "id": msg_id, "result": result}

    @staticmethod
    def _error(msg_id: Any, code: int, message: str) -> Dict[str, Any]:
        return {"jsonrpc": "2.0", "id": msg_id, "error": {"code": code, "message": message}}

    def serve(self, stdin: Any = None, stdout: Any = None) -> None:
        """stdio 循环：逐行读 JSON-RPC，逐行写响应。

        stdio loop: read one JSON-RPC message per line, write one response per line.
        """
        inp = stdin if stdin is not None else sys.stdin
        out = stdout if stdout is not None else sys.stdout
        for line in inp:
            line = line.strip()
            if not line:
                continue
            try:
                message = json.loads(line)
            except ValueError:
                continue
            response = self.handle(message)
            if response:
                out.write(json.dumps(response, ensure_ascii=False) + "\n")
                out.flush()
