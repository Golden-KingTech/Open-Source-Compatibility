from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

from . import __version__
from .checker import load_config, run_checks
from .detector import detect_project_files
from .host import probe_python
from .reporting import write_html_report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="osc-check", description="Check basic project compatibility for the current environment.")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument("--config", help="Path to a JSON compatibility configuration file.")
    parser.add_argument("--detect-project", action="store_true", help="Detect common project metadata files in the current directory.")
    parser.add_argument("--json", action="store_true", help="Print the report as JSON.")
    parser.add_argument("--html-report", metavar="PATH", help="Write a self-contained HTML compatibility report to PATH.")
    parser.add_argument("--python", metavar="PATH", help="Inspect this Python interpreter instead of the current runtime.")
    parser.add_argument("--strict", action="store_true", help="Return a nonzero status for warnings as well as failures.")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        if args.detect_project:
            detected = detect_project_files()
            if args.json:
                print(json.dumps([item.to_dict() for item in detected], indent=2))
            elif detected:
                print("Detected project files:")
                for item in detected:
                    details = f" ({item.kind})"
                    if item.runtime:
                        details += f" runtime={item.runtime}"
                    if item.dependencies:
                        details += f" dependencies={', '.join(item.dependencies)}"
                    print(f"- {item.path}{details}")
            else:
                print("No supported project files detected.")
            return 0

        config = load_config(args.config) if args.config else {}
        frozen = getattr(sys, "frozen", False)
        executable = args.python
        if executable:
            executable = shutil.which(executable) or str(Path(executable).absolute())
        if frozen and not executable:
            executable = shutil.which("python") or shutil.which("python3")
        host = probe_python(executable, list(config.get("dependencies", {}))) if executable else None
        report = run_checks(config, host=host, host_unavailable=bool(frozen and not executable))

        if args.html_report:
            output_path = write_html_report(report, args.html_report)
            print(f"HTML report written to {output_path}", file=sys.stderr if args.json else sys.stdout)

        if args.json:
            print(json.dumps(report.to_dict(), indent=2))
        elif not args.html_report:
            print(f"OS: {report.os} {report.os_release}")
            print(f"Architecture: {report.architecture}")
            print(f"Python: {report.python_version}")
            print("\nCompatibility checks:")
            for check in report.checks:
                symbol = {"pass": "[PASS]", "warn": "[WARN]", "fail": "[FAIL]"}.get(check.status, "[?]")
                print(f"{symbol} {check.name}: {check.message}")
            print(f"\nCompatibility score: {report.score}%")

        rejected = {"fail", "warn"} if args.strict else {"fail"}
        return 1 if any(check.status in rejected for check in report.checks) else 0
    except (OSError, ValueError) as exc:
        print(f"osc-check: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
