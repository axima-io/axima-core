# Changelog

Format based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

## [0.1.0] - 2026-12-22

### Added

- DFA and NFA with epsilon-closure simulation.
- Subset construction (NFA→DFA) and DFA minimization (partition refinement).
- Verified equivalence on 5 words × 5 strings; supports compiler lexer keywords.
- Real-data tests (REAL_DATA.md) and integration tests; CLI (`auto-match`) and MCP tool.
