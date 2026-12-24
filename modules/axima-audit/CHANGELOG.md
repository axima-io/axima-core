# Changelog

Format based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

## [0.1.0] - 2026-12-22

### Added

- `AuditLog` / `Event` append-only event log with hash chaining.
- `append` / `verify` / `query` / `snapshot` with tamper/deletion detection.
- Real-data tests (5 events, 3 reverse-verification tests) and integration tests.
- CLI plugins (`audit-snapshot` / `audit-verify`) and MCP tools (`audit_build` / `audit_verify`).
