# Changelog

All notable changes to this project will be documented in this file.

Format based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.1.0] - 2026-12-22

### Added

- `is_cjk` / `cjk_ratio` for CJK character detection and ratio.
- `segment` with dictionary-driven forward maximum matching (custom dictionary supported).
- `ngrams` character n-grams with optional cjk-only filter.
- `frequencies` token frequency counts.
- `cjk_chunks` bounded CJK-aware text splitting.
- Zero-dependency test suite in `test_cjk.py`.
