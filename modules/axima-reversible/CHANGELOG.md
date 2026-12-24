# Changelog

Format based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

## [0.1.0] - 2026-12-22

### Added

- Dictionary coding + delta coding + varint for 100% lossless round-trip.
- `encode` / `decode` / `verify_roundtrip` / byte-level `ratio`.
- Real-data tests (round-trip, repeated-text compression, tamper detection) and integration tests.
- CLI plugins (`rev-encode` / `rev-roundtrip`) and MCP tools (`rev_encode` / `rev_roundtrip`).
