# Changelog

Format based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

## [0.1.0] - 2026-12-22

### Added

- `StreamCompressor` / `StreamState` / `Receipt` incremental compression.
- Chained hash receipts with tamper detection (history + state).
- Real-data tests (8 feeds) and two reverse-verification tests.
- CLI plugin (`stream-run`) and MCP tool (`stream_compress`).
