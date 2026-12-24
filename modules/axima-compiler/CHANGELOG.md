# Changelog

Format based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

## [0.1.0] - 2026-12-22

### Added

- Lexer, Pratt parser, AST, bytecode codegen and stack VM.
- Arithmetic/comparison/logic/variables/parentheses.
- Triple verification (AST interpreter == VM == Python eval) on 16 expressions.
- Real-data and integration tests; CLI (`compile-run` / `compile-bytecode`) and MCP tools.
