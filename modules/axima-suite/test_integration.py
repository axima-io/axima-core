"""真实集成测试：axima-suite 能被 Agent 通过 CLI/MCP 调用 + 真实接入兄弟模块。"""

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
suite = _load_module("suite_core", os.path.join(HERE, "suite.py"))
suite_cli = _load_module("suite_cli", os.path.join(HERE, "cli.py"))
suite_mcp = _load_module("suite_mcp", os.path.join(HERE, "mcp_tool.py"))


def test_cli_registered_and_discoverable() -> None:
    app = axima_cli.CLI()
    suite_cli.register(app)
    names = {c.name for c in app.commands}
    assert {"suite-run", "suite-verify", "suite-reproduce"} <= names
    discovered = axima_cli.CLI()
    found = discovered.discover(PARENT)
    assert "suite-run" in found
    print(f"    [INFO] discover() found suite-run among {len(found)} commands")


def test_cli_run_output() -> None:
    import contextlib
    import io
    app = axima_cli.CLI()
    suite_cli.register(app)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = app.run(["axima", "suite-run"])
    assert code == 0
    data = json.loads(buf.getvalue())
    assert data["verify"] is True
    assert len(data["results"]) == 21
    assert len(data["modules"]) == 7
    assert "unit-fidelity" in data["table"]
    print(f"    [INFO] suite-run commitment={data['commitment'][:16]}")


def test_mcp_tools_callable() -> None:
    server = axima_mcp.MCPServer(name="axima-suite-test")
    suite_mcp.register(server)
    names = {t.name for t in server.tools}
    assert {"suite_run", "suite_verify", "suite_reproduce"} <= names

    def call(name, args):
        result = server.handle({
            "jsonrpc": "2.0", "id": 1, "method": "tools/call",
            "params": {"name": name, "arguments": args},
        })
        return json.loads(result["result"]["content"][0]["text"])

    run = call("suite_run", {"budgets": [2, 3]})
    assert run["verify"] is True and len(run["results"]) == 14
    ver = call("suite_verify", {"budgets": [2, 3]})
    assert ver["verify"] is True
    rep = call("suite_reproduce", {"budgets": [2, 3]})
    assert rep["reproducible"] is True
    print(f"    [INFO] MCP suite_run/verify/reproduce all callable")


def test_real_modules_loaded() -> None:
    """确认真实接入的是兄弟仓库源文件（非 mock）。"""
    r = suite.run_suite(PARENT, suite.DEFAULT_CORPUS, [2])
    mods = {x.module for x in r.results}
    assert mods == {"compress", "quality", "hierarchical", "code", "doc", "data", "reversible"}
    # 每条结果来自真实模块调用，带可信指标
    for x in r.results:
        assert x.metrics, f"{x.module} has no real metrics"
        assert x.deterministic is True
    print("    [INFO] 7 real sibling modules loaded and executed via importlib")


def main() -> int:
    tests = [
        test_cli_registered_and_discoverable,
        test_cli_run_output,
        test_mcp_tools_callable,
        test_real_modules_loaded,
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
        print(f"[FAIL] axima-suite integration: {failures} failed")
        return 1
    print("[PASS] axima-suite integration all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
