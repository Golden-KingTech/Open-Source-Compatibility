# Changelog

All notable changes to this project will be documented here.

## [Unreleased]

- Portable executable build workflow and SHA-256 archives for Windows, Linux and macOS ARM64.
- Static project website with local JSON report viewer.
- Explicit host interpreter selection and warnings when no host Python is available.
- Strict exit status, CLI version flag and clean combined JSON/HTML output.
- Corrected Python maximum minor-version handling and added regression tests.

## [0.4.0] - 2026-09-30

### Added

- Self-contained HTML compatibility reports
- `--html-report PATH` CLI option
- Environment, check-result, and score sections in generated reports
- HTML escaping for dynamic content
- Automatic creation of report output directories
- Focused tests for report generation and CLI integration

## [0.3.0] - 2026-09-26

### Added

- Automatic project metadata detection
- Detection for `pyproject.toml`, `requirements.txt`, `package.json`, and common lockfiles
- CLI support for project detection
- Tests and documentation for project-file discovery

## [0.2.0] - 2026-09-22

### Added

- Dependency version ranges with comma-separated constraints
- Configuration validation for unknown keys and invalid dependency shapes
- Tests for version ranges and validation

## [0.1.0] - 2026-09-20

### Added

- Cross-platform environment detection
- Python minimum and maximum version checks
- Supported operating-system checks
- Installed dependency checks
- Compatibility scoring
- JSON configuration support
- Human-readable CLI output
- JSON report output
- Automated test suite
- GitHub Actions compatibility matrix
- Contribution guidelines
