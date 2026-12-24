# Changelog

All notable changes to this project will be documented in this file.

Format based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.1.0] - 2026-12-22

### Added

- `Compressor` unified interface and deterministic `ScoreCompressor`.
- `Item` / `CompressResult` / `VerificationReport` dataclasses with manifests.
- Code, document and structured-data adapters with scenario-specific scoring.
- `verify()` independent verifiability checks (subset / unique / coverage).
- Zero-dependency test suite in `test_compress.py`.

## [0.2.0] - 2026-12-22

### Added

- `FluxCompressor`: revocation detection, near-duplicate removal, dual-channel
  retention (critical + score) and a decision `CompressionTrace`.
- `fidelity()` information-fidelity metric and optional `min_fidelity` in `verify()`.
- Real-data tests (real code / document / JSON config) and an end-to-end run
  on this module's real README, with reverse verification of all three mechanisms.
