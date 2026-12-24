# Changelog

Format based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

## [0.1.0] - 2026-12-22

### Added

- B+tree index (insert/split/get/range) verified against sorted dict.
- Table storage with primary index and query operators.
- Transactions (copy-on-write) and JSON persistence with round-trip verification.
- Real-data and integration tests; CLI (`db-bptree` / `db-table`) and MCP tools.
