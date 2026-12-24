"""真实集成测试：axima-workflow 能被 Agent 通过 CLI/MCP 调用 + 与 flow/plan 定位不同。"""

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
wf_mod = _load_module("wf_core", os.path.join(HERE, "workflow.py"))
wf_cli = _load_module("wf_cli", os.path.join(HERE, "cli.py"))
wf_mcp = _load_module("wf_mcp", os.path.join(HERE, "mcp_tool.py"))


def test_cli_registered_and_discoverable() -> None:
    app = axima_cli.CLI()
    wf_cli.register(app)
    names = {c.name for c in app.commands}
    assert {"wf-run", "wf-fail", "wf-verify"} <= names
    discovered = axima_cli.CLI()
    assert "wf-run" in discovered.discover(PARENT)
    print("    [INFO] discover() found wf-run")


def test_cli_run_and_fail() -> None:
    import contextlib
    import io
    app = axima_cli.CLI()
    wf_cli.register(app)

    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = app.run(["axima", "wf-run"])
    assert code == 0
    data = json.loads(buf.getvalue())
    assert data["success"] is True and data["verify"] is True
    assert len(data["receipts"]) == 3

    buf2 = io.StringIO()
    with contextlib.redirect_stdout(buf2):
        code2 = app.run(["axima", "wf-fail", "publish"])
    assert code2 == 0
    data2 = json.loads(buf2.getvalue())
    assert data2["success"] is False and data2["verify"] is True
    assert data2["final_context"] == {}
    assert "rolled_back" in data2["statuses"]
    print(f"    [INFO] wf-run ok, wf-fail rollback ok, commitment={data['commitment'][:16]}")


def test_mcp_tools_callable() -> None:
    server = axima_mcp.MCPServer(name="axima-workflow-test")
    wf_mcp.register(server)
    names = {t.name for t in server.tools}
    assert {"wf_run", "wf_fail", "wf_verify"} <= names

    def call(name, args):
        result = server.handle({
            "jsonrpc": "2.0", "id": 1, "method": "tools/call",
            "params": {"name": name, "arguments": args},
        })
        return json.loads(result["result"]["content"][0]["text"])

    run = call("wf_run", {})
    assert run["success"] is True and run["verify"] is True
    fail = call("wf_fail", {"fail_at": "publish"})
    assert fail["success"] is False and fail["verify"] is True
    assert fail["final_context"] == {}
    ver = call("wf_verify", {})
    assert ver["verify"] is True
    print("    [INFO] MCP wf_run/wf_fail/wf_verify all callable")


def test_distinct_from_flow_and_plan() -> None:
    """定位区分：flow 只有状态+检查点，无凭证无回滚；本模块每步有 receipt + 回滚。"""
    r = wf_mod.demo_workflow().run({}, fail_at="publish")
    # 每步都有 hash 凭证（flow 的 StepState 没有）
    assert all(x.hash and len(x.hash) == 64 for x in r.receipts)
    assert all(x.prev_hash for x in r.receipts)
    # 失败产生回滚凭证（flow 只标 failed 停止，不回滚）
    assert any(x.step_id.startswith("rollback:") for x in r.receipts)
    assert wf_mod.verify(r) is True
    print("    [INFO] receipts + rollback present (distinct from flow/plan)")


def main() -> int:
    tests = [
        test_cli_registered_and_discoverable,
        test_cli_run_and_fail,
        test_mcp_tools_callable,
        test_distinct_from_flow_and_plan,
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
        print(f"[FAIL] axima-workflow integration: {failures} failed")
        return 1
    print("[PASS] axima-workflow integration all tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
