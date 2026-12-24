<div align="center"><img src="https://raw.githubusercontent.com/alanchan-io/Axima/main/assets/axima-logo.png" width="100" alt="Axima"></div>

# axima-mcp · 把 Axima 能力暴露给 Claude/其它 Agent

纯标准库实现 MCP（Model Context Protocol）stdio JSON-RPC 子集。

## 这是什么 / What is it

**中文**：`axima-mcp` 是 Axima 生态闭环的一块——把 Axima 模块能力包装成 MCP 工具，让 Claude、DSH 或其它 Agent 通过标准 MCP 协议调用。实现 `initialize` / `tools/list` / `tools/call`，stdio 传输，纯标准库。

**English**: `axima-mcp` completes the Axima ecosystem loop — wrap Axima module capabilities as MCP tools so Claude, DSH or other agents can call them over standard MCP. Implements `initialize` / `tools/list` / `tools/call` over stdio, standard library only.

## 如何使用 / How to use

**中文**：

```python
from mcp import MCPServer, Tool

server = MCPServer("axima")
server.register(Tool(
    name="rag_search",
    description="Search Axima docs",
    input_schema={"type": "object", "properties": {"q": {"type": "string"}}},
    handler=lambda args: search(args["q"]),
))
server.serve()  # stdio JSON-RPC loop
```

**English**: Register `Tool`s with a handler, then `serve()` to run the stdio loop.

## 工具 / Tools

**中文**：你可注册任意工具（如 RAG 检索、压缩、分词）。handler 在注册时由你提供；CLI 不执行任意用户输入，只调用已注册 handler。

**English**: Register any tools (RAG search, compression, tokenization...). Handlers are supplied at registration; the server only calls registered handlers, never arbitrary input.

## 免费 / Free

**中文**：Axima 全系列完全免费，不收取任何费用。

**English**: The entire Axima series is free, with no charges.

## 许可 / License

MIT © 2026 alanchan-io
