"""Inspect an explicitly selected Python interpreter without importing project code."""
from __future__ import annotations

import json
import os
import subprocess
import tempfile
from typing import Any

_PROBE = """
import importlib.metadata as metadata
import json
import platform
import sys

versions = {}
for name in json.loads(sys.argv[1]):
    try:
        versions[name] = metadata.version(name)
    except metadata.PackageNotFoundError:
        versions[name] = None
print(json.dumps({"python_version": platform.python_version(), "dependencies": versions}))
"""


def probe_python(executable: str, packages: list[str]) -> dict[str, Any]:
    env = os.environ.copy()
    # PyInstaller may prepend its bundled libraries to the loader search path.
    if "LD_LIBRARY_PATH_ORIG" in env:
        env["LD_LIBRARY_PATH"] = env.pop("LD_LIBRARY_PATH_ORIG")
    elif getattr(__import__("sys"), "frozen", False):
        env.pop("LD_LIBRARY_PATH", None)
    try:
        with tempfile.TemporaryDirectory() as cwd:
            result = subprocess.run(
                [executable, "-c", _PROBE, json.dumps(packages)],
                cwd=cwd, env=env, capture_output=True, text=True, timeout=15, check=True,
            )
        return json.loads(result.stdout)
    except (OSError, subprocess.SubprocessError, ValueError) as exc:
        raise ValueError(f"Could not inspect Python interpreter {executable!r}: {exc}") from exc
