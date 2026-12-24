"""真实集成测试 / Real integration tests.

证明 axima-proof 不是只跑算法检测，而是真正能被 Agent 通过 axima-cli /
axima-mcp 调用：实际把插件注册进这两个宿主，再走它们的真实接口。

Proves the module is callable through real hosts (axima-cli / axima-mcp),
not just algorithm self-tests.
"""

from __future__ import annotations

import json
import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
PARENT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(PARENT, "axima-cli"))
sys.path.insert(0, os.path.join(PARENT, "axima-mcp"))

import importlib.util


def _load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# proof 的 cli.py 与 axima-cli 的 cli.py 同名，必须从明确路径加载避免遮蔽
proof_cli = _load_module("proof_cli", os.path.join(HERE, "cli.py"))
proof_mcp = _load_module("proof_mcp", os.path.join(HERE, "mcp_tool.py"))
from proof import Evidence, verify_evidence


def test_cli_plugin_registered_and_dispatchable() -> None:
    """真实：把 proof 插件注册进 axima-cli，命令应出现在注册表。"""
    from cli import CLI
    app = CLI()
    proof_cli.register(app)
    names = {c.name for c in app.commands}
    assert {"proof-fp", "proof-issue", "proof-verify"} <= names


def test_cli_discover_finds_proof() -> None:
    """真实：axima-cli.discover 扫描父目录应发现 proof 插件。"""
    from cli import CLI
    app = CLI()
    registered = app.discover(PARENT)
    assert "proof-fp" in registered, f"discover 未加载 proof 插件，注册到：{registered}"


def test_cli_issue_then_verify_roundtrip() -> None:
    """真实：CLI 生成证据 → CLI 验证，走完整命令链。"""
    from cli import CLI
    app = CLI()
    proof_cli.register(app)
    issue = app.run(["axima", "proof-issue", "top-k"])
    assert issue == 0
    # 取真实生成的证据写临时文件，再用 CLI verify
    import io
    import contextlib
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        app.run(["axima", "proof-issue"])
    data = json.loads(buf.getvalue())
    path = os.path.join(HERE, "_tmp_evidence.json")
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(data, handle)
    buf2 = io.StringIO()
    with contextlib.redirect_stdout(buf2):
        code = app.run(["axima", "proof-verify", path])
    os.remove(path)
    assert code == 0
    assert "PASS" in buf2.getvalue()


def test_mcp_tools_registered_and_callable() -> None:
    """真实：proof 工具注册进 axima-mcp，tools/list 可见、tools/call 可用。"""
    from mcp import MCPServer
    server = MCPServer(name="axima-proof-test")
    proof_mcp.register(server)
    names = {tool.name for tool in server.tools}
    assert {"proof_issue", "proof_verify", "proof_corpus_fingerprint"} <= names

    listed = server.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}})
    tool_names = {t["name"] for t in listed["result"]["tools"]}
    assert "proof_issue" in tool_names

    issued = server.handle({
        "jsonrpc": "2.0", "id": 2, "method": "tools/call",
        "params": {"name": "proof_issue", "arguments": {}},
    })
    evidence_arg = issued["result"]["content"][0]["text"]
    evidence = json.loads(evidence_arg)

    verified = server.handle({
        "jsonrpc": "2.0", "id": 3, "method": "tools/call",
        "params": {"name": "proof_verify", "arguments": {"evidence": evidence}},
    })
    result = json.loads(verified["result"]["content"][0]["text"])
    assert result["ok"] is True


def test_mcp_verify_rejects_tampered_evidence() -> None:
    """真实：通过 MCP 调用验证篡改证据应失败。"""
    from mcp import MCPServer
    server = MCPServer(name="axima-proof-test")
    proof_mcp.register(server)
    issued = server.handle({
        "jsonrpc": "2.0", "id": 1, "method": "tools/call",
        "params": {"name": "proof_issue", "arguments": {}},
    })
    evidence = json.loads(issued["result"]["content"][0]["text"])
    evidence["metrics"]["fidelity"] = 0.99
    verified = server.handle({
        "jsonrpc": "2.0", "id": 2, "method": "tools/call",
        "params": {"name": "proof_verify", "arguments": {"evidence": evidence}},
    })
    result = json.loads(verified["result"]["content"][0]["text"])
    assert result["ok"] is False


def main() -> int:
    tests = [
        test_cli_plugin_registered_and_dispatchable,
        test_cli_discover_finds_proof,
        test_cli_issue_then_verify_roundtrip,
        test_mcp_tools_registered_and_callable,
        test_mcp_verify_rejects_tampered_evidence,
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
        print(f"[FAIL] axima-proof integration: {failures} test(s) failed")
        return 1
    print("[PASS] axima-proof integration all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
