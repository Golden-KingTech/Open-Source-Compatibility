# Open Source Compatibility

A lightweight command-line tool for checking whether a project is compatible with the environment it is running in.

**Current source version: v0.4.0**

[![Compatibility Tests](https://github.com/Golden-KingTech/Open-Source-Compatibility/actions/workflows/compatibility.yml/badge.svg)](https://github.com/Golden-KingTech/Open-Source-Compatibility/actions/workflows/compatibility.yml) [![Portable executables](https://github.com/Golden-KingTech/Open-Source-Compatibility/actions/workflows/executables.yml/badge.svg)](https://github.com/Golden-KingTech/Open-Source-Compatibility/actions/workflows/executables.yml)

[Project website source](docs/index.html) · [Build artifacts](https://github.com/Golden-KingTech/Open-Source-Compatibility/actions/workflows/executables.yml) · [Releases](https://github.com/Golden-KingTech/Open-Source-Compatibility/releases) · [Distribution guide](docs/DISTRIBUTION.md)

## Current capabilities

- Operating-system checks
- Python-version checks
- Installed dependency version ranges
- Overall compatibility score
- Configuration validation
- Human-readable and JSON output
- Automatic project-file detection
- Self-contained HTML compatibility reports
- Cross-platform GitHub Actions test matrix

## Why this project exists

Open-source projects often work on one machine but fail on another because of operating-system differences, unsupported Python versions, missing dependencies, or project metadata that does not match the current environment.

Open Source Compatibility gives maintainers a small, portable checker they can run locally or in CI to identify those mismatches early and produce useful reports for bug reports and build artifacts.

## Portable builds and report viewer

The build workflow produces standalone CLI archives for Windows x64, Linux x64 and macOS ARM64. Use a successful Actions run or a published tagged release; see the [distribution guide](docs/DISTRIBUTION.md) for checksums, platform limitations and local builds.

The executable checks the host Python selected with `--python PATH` (or discovered on PATH), not its bundled interpreter. If none is available, it reports unverified Python checks as warnings. Metadata discovery is independent of Python availability on the host.

The lightweight project website includes a browser-local JSON report viewer. Generate a report with `osc-check --json`, save it to a file and open it in the viewer. The viewer does not inspect your computer.

## Installation

Clone the repository:

```bash
git clone https://github.com/Golden-KingTech/Open-Source-Compatibility.git
cd Open-Source-Compatibility
```

Install in editable mode:

```bash
python -m pip install -e .
```

For development and testing:

```bash
python -m pip install -e ".[dev]"
```

## Usage

Run a basic environment check:

```bash
osc-check
```

Use a configuration file:

```bash
osc-check --config examples/sample-config.json
```

Return machine-readable output:

```bash
osc-check --config examples/sample-config.json --json
```

Detect common project metadata automatically:

```bash
osc-check --detect-project
```

Project detection recognizes `pyproject.toml`, `requirements.txt`, `package.json`, and common Python/Node lockfiles. It extracts basic runtime and dependency information without adding runtime dependencies to the checker. Discovery is separate from configured checks; Node.js metadata is detected but Node.js packages are not validated.

Generate a shareable HTML report:

```bash
osc-check --config examples/sample-config.json --html-report artifacts/compatibility.html
```

The HTML report is self-contained, dependency-free, and includes environment details, every compatibility check, and the final score. This makes it useful as a CI artifact or attachment to bug reports.

Example terminal output:

```text
OS: Windows 11
Architecture: AMD64
Python: 3.13.2

Compatibility checks:
[PASS] Python: Python 3.13.2 is compatible.
[PASS] Operating system: Windows is supported.

Compatibility score: 100%
```

### CI exit codes

- `0`: no failing checks (warnings allowed).
- `1`: at least one failure, or a warning with `--strict`.
- `2`: invalid configuration or an operational error.

Combine `--json` and `--html-report PATH` to generate both report formats without contaminating JSON stdout. Use `--python PATH` to inspect an explicit Python environment.

## Configuration

Configuration uses JSON:

```json
{
  "min_python": "3.10",
  "max_python": "3.14",
  "supported_os": ["Windows", "Linux", "Darwin"],
  "dependencies": {
    "pytest": ">=8,<9"
  }
}
```

Dependency requirements support exact versions and simple ranges such as `>=2.0,<3.0`, `==8.4.2`, `!=2.1`, `>`, `<`, `>=`, and `<=`.

## Testing

Run:

```bash
pytest
```

GitHub Actions automatically tests supported Python versions on Windows, Ubuntu, and macOS.

## Project quality

This repository includes:

- Automated unit tests
- Cross-platform CI
- Apache-2.0 licensing
- Security policy
- Contribution guidelines
- Issue and pull-request templates
- Changelog and versioned source
- Dependency-light implementation

## Roadmap

- **v0.1** — OS, Python, dependency checks, CLI, JSON output ✓
- **v0.2** — Version ranges and richer configuration validation ✓
- **v0.3** — Project file detection and automated suggestions ✓
- **v0.4** — HTML compatibility reports ✓
- **v0.5** — expanded CI-focused reporting and configuration validation
- **v1.0** — Stable plugin-friendly compatibility framework

## Contributing

Contributions are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Security

Please report vulnerabilities according to [SECURITY.md](SECURITY.md).

## License

Apache License 2.0. See [LICENSE](LICENSE).
