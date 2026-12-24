# Changelog

All notable changes to this project will be documented in this file.

Format based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.1.0] - 2026-12-22

### Added

- `Command` dataclass and `CLI` registry/dispatcher.
- Built-in commands: help, list, version.
- `@cli.command` decorator registration.
- `discover()` plugin loading from `axima-*` directories (trusted dirs only).
- Zero-dependency test suite in `test_cli.py`.
