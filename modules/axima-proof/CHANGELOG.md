# Changelog

Format based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

## [0.1.0] - 2026-12-22

### Added

- `fingerprint_corpus` / `fingerprint_algorithm` / `commit_metrics` sha256 commitments.
- `measure_and_commit` — metrics computed here, no self-reported numbers.
- `verify_evidence` independent recomputation; `ProofChain` Merkle-style chaining.
- Real integration: `cli.py` plugin for axima-cli and `mcp_tool.py` tools for axima-mcp.
- Real-data tests (`test_proof.py`) and real-host integration tests (`test_integration.py`).
