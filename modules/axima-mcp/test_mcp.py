"""统一测试入口 / Unified test entry point.

运行 axima-mcp 全部测试，全部通过则打印
``[PASS] axima-mcp all tests passed``。

纯标准库（unittest 风格断言，零第三方依赖），使用内存流。
Pure standard library (unittest-style assertions, zero third-party deps),
in-memory streams.

运行方式 / Run::

    py test_mcp.py
    python test_mcp.py
"""

from __future__ import annotations

import io
import json
import os
import sys
import traceback

# 确保同目录模块可直接导入 / Ensure sibling imports.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from mcp import MCPServer, Tool, VERSION


def test_initialize() -> None:
    s = MCPServer()
    resp = s.handle({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
    assert resp["result"]["serverInfo"]["name"] == "axima"
    assert resp["result"]["serverInfo"]["version"] == VERSION
    assert "tools" in resp["result"]["capabilities"]


def test_tools_list_empty() -> None:
    s = MCPServer()
    resp = s.handle({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    assert resp["result"]["tools"] == []


def test_register_and_list() -> None:
    s = MCPServer()
    s.register(Tool("echo", "Echo text", {"type": "object", "properties": {"text": {"type": "string"}}}, lambda a: None))
    resp = s.handle({"jsonrpc": "2.0", "id": 3, "method": "tools/list"})
    assert len(resp["result"]["tools"]) == 1
    assert resp["result"]["tools"][0]["name"] == "echo"
    assert "inputSchema" in resp["result"]["tools"][0]


def test_tools_call() -> None:
    s = MCPServer()
    s.register(Tool("add", "Add", {}, lambda a: a["x"] + a["y"]))
    resp = s.handle({
        "jsonrpc": "2.0", "id": 4, "method": "tools/call",
        "params": {"name": "add", "arguments": {"x": 2, "y": 3}},
    })
    assert resp["result"]["content"][0]["text"] == "5"
    assert "isError" not in resp["result"]


def test_tools_call_error() -> None:
    s = MCPServer()
    s.register(Tool("boom", "Fail", {}, lambda a: 1 / 0))
    resp = s.handle({
        "jsonrpc": "2.0", "id": 5, "method": "tools/call",
        "params": {"name": "boom", "arguments": {}},
    })
    assert resp["result"]["isError"] is True
    assert "Error" in resp["result"]["content"][0]["text"]


def test_unknown_tool() -> None:
    s = MCPServer()
    resp = s.handle({
        "jsonrpc": "2.0", "id": 6, "method": "tools/call",
        "params": {"name": "missing", "arguments": {}},
    })
    assert resp["error"]["code"] == -32602


def test_unknown_method() -> None:
    s = MCPServer()
    resp = s.handle({"jsonrpc": "2.0", "id": 7, "method": "nope"})
    assert resp["error"]["code"] == -32601


def test_notification_no_response() -> None:
    s = MCPServer()
    resp = s.handle({"jsonrpc": "2.0", "method": "notifications/initialized"})
    assert resp == {}


def test_stdio_serve() -> None:
    s = MCPServer()
    s.register(Tool("ping", "Ping", {}, lambda a: "pong"))
    lines = [
        json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}),
        json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "ping", "arguments": {}}}),
    ]
    stdin = io.StringIO("\n".join(lines) + "\n")
    stdout = io.StringIO()
    s.serve(stdin, stdout)
    responses = [json.loads(l) for l in stdout.getvalue().strip().splitlines()]
    assert len(responses) == 2
    assert responses[1]["result"]["content"][0]["text"] == "pong"


def main() -> int:
    tests = [
        test_initialize,
        test_tools_list_empty,
        test_register_and_list,
        test_tools_call,
        test_tools_call_error,
        test_unknown_tool,
        test_unknown_method,
        test_notification_no_response,
        test_stdio_serve,
    ]
    failures = 0
    for fn in tests:
        try:
            fn()
            print(f"[PASS] {fn.__name__}")
        except Exception:
            failures += 1
            print(f"[FAIL] {fn.__name__}")
            traceback.print_exc()

    if failures:
        print(f"[FAIL] axima-mcp: {failures} test(s) failed")
        return 1
    print("[PASS] axima-mcp all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
