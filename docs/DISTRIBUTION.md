# Distribution and website

## Portable executables

The Portable executables workflow builds a Windows x64 ZIP containing osc-check.exe, a Linux x64 tar.gz, and a macOS ARM64 tar.gz. Each archive has a SHA-256 checksum and contains the Apache-2.0 license. Build artifacts are available from successful Actions runs (GitHub sign-in may be required). The binaries are unsigned; verify checksums and expect OS security prompts. Linux builds require a compatible glibc version.

Extract the appropriate archive, then run `osc-check.exe --help` on Windows or `./osc-check --help` on Linux/macOS. The executable bundles the CLI runtime, not your project's dependencies. It discovers a Python interpreter on PATH; select the exact project interpreter with `--python PATH` (for example, the Python inside a virtual environment). If no interpreter is found, Python and dependency checks are marked as unverified. Project metadata detection works without a separate Python installation.

For a local build:

```sh
python -m pip install -e ".[dev]" "pyinstaller>=6.11,<7"
python -m PyInstaller --clean --noconfirm --onefile --name osc-check scripts/osc_entry.py
```

A maintainer can publish a release by creating and pushing a new version tag after validating the version and changelog. The workflow builds, tests, and uploads the archives to the matching GitHub release.

## Website

The static website is located at [index.html](index.html). It uses no external libraries or analytics. The JSON viewer processes the selected report locally and does not perform environment checks.

To preview locally:

```sh
python -m http.server 8000 --directory docs
```

Visit http://localhost:8000. To publish with GitHub Pages, choose Settings → Pages → Deploy from a branch → main → /docs → Save. The expected URL is https://golden-kingtech.github.io/Open-Source-Compatibility/ once enabled. Do not advertise it as live until deployment succeeds.
