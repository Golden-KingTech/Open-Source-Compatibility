from __future__ import annotations

import importlib.metadata
import json
import platform
import re
import sys
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any


@dataclass
class CheckResult:
    name: str
    status: str
    message: str


@dataclass
class CompatibilityReport:
    os: str
    os_release: str
    architecture: str
    python_version: str
    checks: list[CheckResult]
    score: int

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def get_environment() -> dict[str, str]:
    return {
        "os": platform.system() or "Unknown",
        "os_release": platform.release() or "Unknown",
        "architecture": platform.machine() or "Unknown",
        "python_version": platform.python_version(),
    }


def version_tuple(version: str) -> tuple[int, ...]:
    parts: list[int] = []
    for piece in version.split("."):
        match = re.match(r"\d+", piece)
        if not match:
            break
        parts.append(int(match.group()))
    return tuple(parts)


def validate_config(config: dict[str, Any]) -> None:
    allowed = {"min_python", "max_python", "supported_os", "dependencies"}
    unknown = sorted(set(config) - allowed)
    if unknown:
        raise ValueError(f"Unknown configuration key(s): {', '.join(unknown)}")

    if "supported_os" in config and not isinstance(config["supported_os"], list):
        raise ValueError("supported_os must be a list.")

    dependencies = config.get("dependencies", {})
    if not isinstance(dependencies, dict):
        raise ValueError("dependencies must be an object mapping package names to version requirements.")

    for package, requirement in dependencies.items():
        if not isinstance(package, str) or not package.strip():
            raise ValueError("Dependency names must be non-empty strings.")
        if requirement is not None and not isinstance(requirement, str):
            raise ValueError(f"Dependency requirement for {package} must be a string or null.")


def check_python(config: dict[str, Any], version: str | None = None) -> CheckResult:
    version = version or platform.python_version()
    current = version_tuple(version)
    minimum = config.get("min_python")
    maximum = config.get("max_python")

    if minimum and current < version_tuple(str(minimum)):
        return CheckResult("Python", "fail", f"Python {version} is below minimum {minimum}.")
    if maximum and current[:len(version_tuple(str(maximum)))] > version_tuple(str(maximum)):
        return CheckResult("Python", "fail", f"Python {version} is above maximum {maximum}.")
    return CheckResult("Python", "pass", f"Python {version} is compatible.")


def check_os(config: dict[str, Any]) -> CheckResult:
    supported = [str(item).lower() for item in config.get("supported_os", [])]
    current = (platform.system() or "Unknown").lower()
    if supported and current not in supported:
        return CheckResult("Operating system", "fail", f"{platform.system()} is not listed in supported_os.")
    return CheckResult("Operating system", "pass", f"{platform.system()} is supported.")


def _compare_versions(installed: str, operator: str, required: str) -> bool:
    left, right = version_tuple(installed), version_tuple(required)
    return {
        "==": left == right,
        "!=": left != right,
        ">=": left >= right,
        "<=": left <= right,
        ">": left > right,
        "<": left < right,
    }[operator]


def version_satisfies(installed: str, requirement: str) -> bool:
    """Evaluate simple comma-separated PEP-440-style comparisons without extra dependencies."""
    for clause in (part.strip() for part in requirement.split(",")):
        if not clause:
            continue
        match = re.fullmatch(r"(==|!=|>=|<=|>|<)?\s*([0-9][0-9A-Za-z.\-_+]*)", clause)
        if not match:
            raise ValueError(f"Unsupported version requirement: {clause}")
        operator = match.group(1) or "=="
        if not _compare_versions(installed, operator, match.group(2)):
            return False
    return True


def check_dependencies(config: dict[str, Any], versions: dict[str, str | None] | None = None) -> list[CheckResult]:
    results: list[CheckResult] = []
    for package, requirement in config.get("dependencies", {}).items():
        try:
            installed = importlib.metadata.version(package) if versions is None else versions.get(package)
            if installed is None:
                raise importlib.metadata.PackageNotFoundError(package)
        except importlib.metadata.PackageNotFoundError:
            results.append(CheckResult(package, "fail", f"{package} is not installed."))
            continue

        if requirement:
            try:
                compatible = version_satisfies(installed, requirement)
            except ValueError as exc:
                results.append(CheckResult(package, "warn", str(exc)))
                continue
            if not compatible:
                results.append(CheckResult(package, "warn", f"Installed {installed}; requirement is {requirement}."))
                continue

        results.append(CheckResult(package, "pass", f"Installed version {installed}."))

    return results


def calculate_score(checks: list[CheckResult]) -> int:
    if not checks:
        return 100
    weights = {"pass": 1.0, "warn": 0.5, "fail": 0.0}
    total = sum(weights.get(check.status, 0.0) for check in checks)
    return round((total / len(checks)) * 100)


def run_checks(config: dict[str, Any] | None = None, *, host: dict[str, Any] | None = None, host_unavailable: bool = False) -> CompatibilityReport:
    config = config or {}
    validate_config(config)
    env = get_environment()
    if host_unavailable:
        env["python_version"] = "Not detected"
        checks = [CheckResult("Python", "warn", "No host Python selected; use --python PATH."), check_os(config)]
        checks.extend(CheckResult(name, "warn", "Not checked: no host Python selected.") for name in config.get("dependencies", {}))
    else:
        if host is not None:
            env["python_version"] = host["python_version"]
        checks = [check_python(config, env["python_version"]), check_os(config)]
        checks.extend(check_dependencies(config, host["dependencies"] if host is not None else None))
    return CompatibilityReport(
        os=env["os"], os_release=env["os_release"], architecture=env["architecture"],
        python_version=env["python_version"], checks=checks, score=calculate_score(checks)
    )


def load_config(path: str | Path) -> dict[str, Any]:
    config_path = Path(path)
    with config_path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, dict):
        raise ValueError("Configuration root must be a JSON object.")
    validate_config(data)
    return data
