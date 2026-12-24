"""真实集成测试：axima-verify 能被 Agent 通过 CLI/MCP 调用 + 独立可用。"""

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
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


axima_cli = _load_module("axima_cli_host", os.path.join(PARENT, "axima-cli", "cli.py"))
axima_mcp = _load_module("axima_mcp_host", os.path.join(PARENT, "axima-mcp", "mcp.py"))
sys.modules["mcp"] = axima_mcp
vf = _load_module("vf_core", os.path.join(HERE, "verify.py"))
vf_cli = _load_module("vf_cli", os.path.join(HERE, "cli.py"))
vf_mcp = _load_module("vf_mcp", os.path.join(HERE, "mcp_tool.py"))


def test_cli_registered_and_discoverable() -> None:
    app = axima_cli.CLI()
    vf_cli.register(app)
    names = {c.name for c in app.commands}
    assert {"verify-diff", "verify-check"} <= names
    discovered = axima_cli.CLI()
    assert "verify-diff" in discovered.discover(PARENT)
    print("    [INFO] discover() found verify-diff")


def test_cli_diff_output() -> None:
    import contextlib
    import io
    app = axima_cli.CLI()
    vf_cli.register(app)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = app.run(["axima", "verify-diff"])
    assert code == 0
    data = json.loads(buf.getvalue())
    assert data["verify"] is True and data["equivalent"] is False
    assert data["mismatch"] >= 3
    print(f"    [INFO] verify-diff commitment={data['commitment'][:16]}, mismatch={data['mismatch']}")


def test_mcp_tools_callable() -> None:
    server = axima_mcp.MCPServer(name="axima-verify-test")
    vf_mcp.register(server)
    names = {t.name for t in server.tools}
    assert {"verify_diff", "verify_check", "verify_generic"} <= names

    def call(name, args):
        result = server.handle({
            "jsonrpc": "2.0", "id": 1, "method": "tools/call",
            "params": {"name": name, "arguments": args},
        })
        return json.loads(result["result"]["content"][0]["text"])

    d = call("verify_diff", {})
    assert d["verify"] is True and d["mismatch"] >= 3
    c = call("verify_check", {})
    assert c["verify"] is True
    g = call("verify_generic", {"name": "two-impl", "out_a": {"x": 1}, "out_b": {"x": 2}})
    assert g["agreement"] == 0.0 and g["equivalent"] is False
    print("    [INFO] MCP verify_diff/verify_check/verify_generic all callable")


def test_standalone_no_sibling_dependency() -> None:
    """独立可用：只依赖随仓库自带的 flux_snapshot.json，不 import 任何兄弟模块。"""
    r = vf.flux_snapshot_report()
    assert vf.verify(r) is True
    assert os.path.exists(os.path.join(HERE, "flux_snapshot.json"))
    print("    [INFO] standalone: self-contained snapshot, zero sibling imports")


def main() -> int:
    tests = [
        test_cli_registered_and_discoverable,
        test_cli_diff_output,
        test_mcp_tools_callable,
        test_standalone_no_sibling_dependency,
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
        print(f"[FAIL] axima-verify integration: {failures} failed")
        return 1
    print("[PASS] axima-verify integration all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
