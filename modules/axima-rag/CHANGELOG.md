# Changelog

All notable changes to this project will be documented in this file.

Format based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.1.0] - 2026-12-22

### Added

- `tokenize` with CJK char/bigram and English word handling.
- `chunk_text` with size and overlap.
- `Document` / `Chunk` / `Hit` dataclasses.
- `BM25Index` with configurable k1/b and interpretable term contributions.
- Zero-dependency test suite in `test_rag.py`.
