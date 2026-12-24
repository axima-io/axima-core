"""真实集成测试：axima-compress-doc 能被 Agent 通过 CLI/MCP 调用。"""

from __future__ import annotations

import importlib.util
import json
import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
PARENT = os.path.dirname(HERE)
sys.path.insert(0, HERE)


def _load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module  # dataclass 等装饰器需要模块在 sys.modules 中
    spec.loader.exec_module(module)
    return module


# 用明确路径加载宿主，避免与本项目自己的 cli.py / doc.py 同名遮蔽
axima_cli = _load_module("axima_cli_host", os.path.join(PARENT, "axima-cli", "cli.py"))
axima_mcp = _load_module("axima_mcp_host", os.path.join(PARENT, "axima-mcp", "mcp.py"))
sys.modules["mcp"] = axima_mcp  # 让插件里的 from mcp import Tool 可用
doc_cli = _load_module("doc_cli", os.path.join(HERE, "cli.py"))
doc_mcp = _load_module("doc_mcp", os.path.join(HERE, "mcp_tool.py"))


def test_cli_registered_and_discoverable() -> None:
    from_import = axima_cli.CLI()
    doc_cli.register(from_import)
    assert "doc-outline" in {c.name for c in from_import.commands}
    # discover 用全新 app，避免先注册导致差集为空
    discovered = axima_cli.CLI()
    assert "doc-outline" in discovered.discover(PARENT)


def test_cli_outline_output() -> None:
    import contextlib
    import io
    app = axima_cli.CLI()
    doc_cli.register(app)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = app.run(["axima", "doc-outline"])
    assert code == 0
    data = json.loads(buf.getvalue())
    assert len(data["headings"]) == 5


def test_mcp_tool_callable() -> None:
    server = axima_mcp.MCPServer(name="axima-doc-test")
    doc_mcp.register(server)
    assert "doc_outline" in {t.name for t in server.tools}
    result = server.handle({
        "jsonrpc": "2.0", "id": 1, "method": "tools/call",
        "params": {"name": "doc_outline", "arguments": {"text": "# 标题\n正文丢弃\n## 子标题\n- 要点\n"}},
    })
    data = json.loads(result["result"]["content"][0]["text"])
    assert data["headings"] == ["标题", "子标题"]
    assert data["bullets"] == 1


def main() -> int:
    tests = [test_cli_registered_and_discoverable, test_cli_outline_output, test_mcp_tool_callable]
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
        print(f"[FAIL] axima-compress-doc integration: {failures} failed")
        return 1
    print("[PASS] axima-compress-doc integration all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
